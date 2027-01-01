"""Summarize paired trials. Keep incomplete pairs visible and diagnostics separate."""

import argparse
from collections import defaultdict
import hashlib
from html import escape
import json
from pathlib import Path
from statistics import median
from compatibility import hermes_audit

NAMES = {
    "claude": "Claude Code",
    "codex": "Codex",
    "hermes": "Hermes Agent",
    "antigravity": "Antigravity",
}


def collect(folder):
    manifest = json.loads((folder / "manifest.json").read_text())
    rows = []
    for t in manifest["trials"]:
        data = folder / (t["id"] + ".json")
        d: dict = (
            json.loads(data.read_text()) if data.exists() else {"status": "missing"}
        )
        case = t["case"]
        marker = hashlib.sha256((folder.name + t["id"]).encode()).hexdigest()[:12]
        score = d.get("grade", {}).get("passed" if case == "reports" else "screen")
        clean = not (d.get("workspace_changed") or d.get("observed_tools"))
        rows.append(
            {
                **t,
                **d,
                "blind_id": marker,
                "score": score if clean and d["status"] == "ok" else None,
            }
        )
    return rows


def summarize(rows):
    groups = defaultdict(lambda: defaultdict(dict))
    for row in rows:
        groups[row["case"], row["host"]][row["rep"]][row["arm"]] = row
    out = []
    for (case, host), group in sorted(groups.items()):
        pairs = [
            (r["raw"], r["skill"])
            for r in group.values()
            if all(r[a]["score"] is not None for a in ["raw", "skill"])
        ]
        wins = sum(b["score"] and not a["score"] for a, b in pairs)
        losses = sum(a["score"] and not b["score"] for a, b in pairs)
        stats = dict(
            case=case,
            host=host,
            planned=len(group),
            paired=len(pairs),
            skill_only=wins,
            raw_only=losses,
            ties=len(pairs) - wins - losses,
            missing_or_invalid=len(group) - len(pairs),
            delta=(wins - losses) / len(pairs) if pairs else None,
        )
        for idx, arm in enumerate(("raw", "skill")):
            stats[arm] = sum(p[idx]["score"] for p in pairs)
            stats[arm + "_seconds"] = (
                round(median(p[idx]["seconds"] for p in pairs), 1) if pairs else None
            )
            matched = [p[idx] for p in pairs]
            stats[arm + "_models"] = sorted(
                {r.get("model") or "undisclosed" for r in matched}
            )
            for key in ("input", "output"):
                values = [
                    (r.get("usage") or {}).get(
                        key + "_tokens", (r.get("usage") or {}).get(key)
                    )
                    for r in matched
                ]
                stats[arm + "_" + key + "_median"] = (
                    median(values) if values and None not in values else None
                )
            costs = [r.get("usd") for r in matched]
            stats[arm + "_reported_usd"] = (
                round(sum(costs), 6) if costs and None not in costs else None
            )
        out.append(stats)
    return out


def chart(stats):
    html = """<!doctype html><html><head><meta charset="utf-8"><style>
    body{font:14px var(--font-sans,system-ui);color:var(--foreground,inherit);margin:0}
    section{margin:14px 0 18px} h3{font-size:15px;margin:0 0 5px}
    .row{display:grid;grid-template-columns:110px 1fr;gap:6px;align-items:center;padding:6px 0;border-bottom:1px solid var(--border,#8885)}
    .value{display:grid;grid-template-columns:1fr 53px;align-items:center;gap:9px;font:12px var(--font-mono,monospace);text-align:right}
    .track{background:var(--secondary,#8882);border-radius:3px;overflow:hidden}
    i{display:block;height:9px;background:var(--chart-2,#008475)}
    .raw i,i.raw{background:var(--chart-1,#5562c3)}
    header{display:flex;gap:18px;font-size:13px} header i{display:inline-block;width:12px;margin-right:6px}
    small{display:block;font-size:12px;line-height:1.5;color:var(--muted-foreground,inherit)}
    </style></head><body><header><span><i class="raw"></i>Raw brief</span><span><i></i>Long Run</span></header>"""
    for case in sorted({s["case"] for s in stats}, key=lambda x: x != "reports"):
        title = (
            "All five reports correct on 51 databases"
            if case == "reports"
            else "Intake screen · " + escape(case)
        )
        html += f"<section><h3>{title}</h3>"
        for s in stats:
            if s["case"] != case:
                continue
            n = s["paired"]
            html += f'<div class="row"><span>{NAMES[s["host"]]}</span><div>'
            for arm in ("raw", "skill"):
                rate = 100 * s[arm] / n if n else 0
                html += f'<div class="value {arm}"><div class="track"><i style="width:{rate}%"></i></div>{s[arm]} / {n}</div>'
            if s["missing_or_invalid"]:
                html += f"<small>{s['missing_or_invalid']} pairs unscored</small>"
            html += "</div></div>"
        html += "</section>"
    return (
        html
        + "<small>Counts are successes among complete pairs. Intake uses text checks and needs human review. Each database is a test input within a trial.</small></body></html>"
    )


def report(folder):
    rows = collect(folder)
    audits = {
        r["id"]: hermes_audit(r["answer"])
        for r in rows
        if r["host"] == "hermes"
        and r["case"] in ("ready", "revise")
        and r.get("answer")
    }
    (folder / "compatibility.json").write_text(json.dumps(audits, indent=2))
    stats = summarize(rows)
    (folder / "summary.json").write_text(json.dumps(stats, indent=2))
    html = chart(stats)
    warnings = [escape(k) for k, v in audits.items() if not v["compatible"]]
    if warnings:
        html = html.replace(
            "</body>",
            "<p>Hermes compatibility failed or could not be verified for "
            + ", ".join(warnings)
            + ". See compatibility.json.</p></body>",
        )
    (folder / "chart.html").write_text(html)
    blind = [
        {"id": r["blind_id"], "case": r["case"], "answer": r["answer"]}
        for r in rows
        if r["case"] != "reports" and r.get("answer")
    ]
    (folder / "blind.json").write_text(
        json.dumps(sorted(blind, key=lambda x: x["id"]), indent=2, ensure_ascii=False)
    )
    (folder / "key.json").write_text(
        json.dumps({r["blind_id"]: r["id"] for r in rows}, indent=2)
    )
    for s in stats:
        print(
            s["case"],
            s["host"],
            "raw",
            s["raw"],
            "skill",
            s["skill"],
            "paired",
            s["paired"],
            "of",
            s["planned"],
        )
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    report(parser.parse_args().folder)
