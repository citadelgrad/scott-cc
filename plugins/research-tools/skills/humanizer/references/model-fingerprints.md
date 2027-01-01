# Frontier Model Fingerprints & Register Calibration

Modern models rarely sound like 2023 ChatGPT. Each major model family has its own stylistic habits, and prompts that tell models to "sound more human" create a fourth distinct category: **second-order anti-AI slop**.

Use this guide during **Pass 0 (Triage)** to diagnose what is driving the artificial feel, and during **Pass 3 (Self-Audit)** to catch tells you introduced while editing.

---

## 1. Model-Family Diagnostic Profiles

### Claude 4 / 4.5 / 4.6 (Opus & Sonnet)

Claude writes cleaner, more coherent prose than older LLMs, so its tells are quieter and harder to spot on a skim.

**Signature habits:**
- **Sincerity adverbs:** *genuinely*, *honestly*, *quietly*, *actually*, *cleanly*, *precisely*.
- **Conversational bridge openers:** *"Here's the thing:"*, *"Here's what matters:"*, *"Here's where it gets interesting:"*, *"Look,"*.
- **Colon-punchline fragments:** *"The catch: permissions."*, *"The result: silent data loss."*, *"One caveat: latency."*
- **Self-interrupting parentheticals:** *"(and yes, we checked the logs)"*, *"(which, to be fair, is reasonable)"*.
- **Polite academic hedging:** *"That said,"*, *"To be fair,"*, *"To be clear,"*, *"Worth noting:"*, *"In practice,"*.
- **Favorite technical metaphors:** *load-bearing*, *does the heavy lifting*, *pulls double duty*, *earns its keep*, *sits at the boundary*.
- **Overly neat synthesis:** Ending every section with a reflective, balanced paragraph that resolves tension tidily instead of leaving messy reality alone.

**Editing focus:** Strip sincerity adverbs, merge colon-punchline fragments into normal sentences, delete parenthetical winks, and cut tidy wrap-up sentences.

---

### GPT-5 / 5.x & Reasoning Models (o3 / o4-mini)

GPT-5-class and reasoning models lean toward high-clarity executive/copywriter cadence: structured, punchy, and slightly breathless.

**Signature habits:**
- **Staccato stacks:** *"No fluff. No guesswork. Just signal."* / *"Fast. Predictable. Boring in the best way."*
- **Aggressive negative parallelism & reframing:** *"It isn't X—it's Y."*, *"This isn't a bug; it's a boundary problem."*, *"You're not lacking features; you're lacking focus."*
- **Setup-reversal copy:** *"Five dashboards, and none of them answer the question."*, *"Everything scaled. Your schema didn't."*
- **Rhetorical micro-questions:** *"The result?"*, *"The catch?"*, *"The tradeoff?"*, *"Why does this matter?"*
- **Defensive corrective framing:** *"X does not inherently mean Y"*, *"Importantly, this should not be confused with..."*, *"That does not imply..."*
- **Micro-summary scaffolds:** *"Short version:"*, *"Bottom line:"*, *"TL;DR:"*, and bold-label bullet lists (`- **Tradeoff:** ...`) for every concept.
- **One-line aphorism closers:** *"Clarity wins."*, *"Tools don't ship software. Teams do."*

**Editing focus:** Dissolve staccato bursts into normal sentences, kill strawman denials (*"not X, it's Y"*), remove defensive disclaimers that nobody asked for, and replace copywriter hooks with plain explanation.

---

### Gemini 2.5 / 3.x

Gemini models often default to structured, encyclopedic, textbook-style exposition.

**Signature habits:**
- **Formal transitional signposting:** Sentence-initial *"Crucially,"*, *"Ultimately,"*, *"In essence,"*, *"Furthermore,"*, *"Moreover,"*, *"By doing so,"*, *"Consequently,"*.
- **Meta-structural previews and recaps:** *"To understand X, we must first examine Y."*, *"This section breaks down the three core pillars..."*, *"Taken together, these factors demonstrate..."*.
- **Colon-led taxonomy blocks:** Grouping almost every explanation into neat labeled categories or numbered pillars even when a two-sentence paragraph would do.
- **Symmetrical pros/cons:** Carefully balancing every criticism with an equal-length praise clause (*"While X introduces overhead, it also offers compelling advantages in Y"*).
- **Classic significance verbs still leaking through:** *represents a fundamental shift*, *underscores*, *facilitates*, *encompasses*, *leveraging*.

**Editing focus:** Cut roadmap sentences and formal adverb openers, collapse redundant category headers into direct prose, and allow asymmetrical emphasis where one point actually matters more than another.

---

### Second-Order "Anti-AI" / Over-Humanized Slop

This shows up when a draft was already run through a naive "make it sound human" prompt, or when an editor over-applies a blacklist.

**Signature habits:**
- **Performative casualness:** Forced *"honestly"*, *"real talk"*, *"look,"*, *"I genuinely don't know how to feel about this one"*, slang dropped into otherwise formal prose.
- **LinkedIn/Substack cadence:** Every sentence on its own line. One-word dramatic beats (*"Seriously."*, *"Full stop."*, *"Read that again."*).
- **Flat, punctuation-starved prose:** After hard-banning em dashes, every sentence becomes a short Subject-Verb-Object period chain with zero rhythmic variety.
- **Manufactured folksiness or fake vulnerability:** Claiming *"I used to get this wrong too"* or inventing folksy analogies that add no information.
- **Over-stripped sterility:** Removing every rhetorical device and opinion until the draft reads like a bureaucratic manual.

**Editing focus:** Restore natural rhythm (mix short and long sentences, varied punctuation), drop fake-casual fillers, and ground voice in concrete observation rather than performed personality.

---

## 2. Register Calibration Examples

Authentic human prose changes shape across genres. Use these before/after pairs to avoid pushing every document toward the same casual blog voice.

### Technical Documentation / README

**AI-sounding:**
> Here's the thing about database migrations: they shouldn't feel like defusing a bomb. `pgshift` isn't just another migration runner—it's a load-bearing safety net. No lockups. No downtime. Just clean, predictable schema evolution.

**Human (docs register):**
> `pgshift` runs PostgreSQL schema migrations without blocking reads or writes on large tables. It rewrites `ALTER TABLE` operations into expand-and-contract steps and aborts automatically if lock wait time exceeds your configured timeout.

---

### Incident Postmortem

**AI-sounding:**
> On paper, the failover looked solid. In practice, DNS caching quietly undermined our recovery window, underscoring the gap between theoretical resilience and real-world operations. That said, this does not inherently invalidate our multi-region architecture. The takeaway? Test TTLs under load.

**Human (postmortem register):**
> Failover took 14 minutes instead of the target 2 minutes because the old primary's DNS record carried a 900-second TTL. Our multi-region routing worked once clients re-resolved, so the fix is lowering the record TTL to 60 seconds and adding a TTL check to the monthly failover drill.

---

### Executive Update / Memo

**AI-sounding:**
> I'm thrilled to share that Q3 marked a pivotal moment for the checkout platform! By streamlining vendor integrations and fostering cross-functional alignment, the team quietly delivered meaningful gains across reliability and conversion. Looking ahead, the future looks bright as we continue this momentum into Q4.

**Human (executive register):**
> Checkout uptime reached 99.98% in Q3 (up from 99.81% in Q2) after we removed the synchronous fraud-vendor call from the payment path. Two open risks for Q4: card-network token refresh failures still affect 0.4% of renewals, and EU SCA retries need a dedicated owner by October 15.

---

### First-Person Engineering Essay

**AI-sounding:**
> I genuinely don't know how to feel about autonomous coding agents anymore. Half of Twitter thinks engineers are obsolete; the other half swears it's all hype. Honestly? The truth sits somewhere messier—and quietly more interesting. Because the real bottleneck isn't writing code. It's knowing what to delete. Full stop.

**Human (essay register):**
> After six months of letting coding agents open pull requests on our repo, my main problem is no longer generation speed; it is review fatigue. The agents produce plausible diffs faster than I can verify their assumptions, and the bugs they miss are usually stale invariants rather than syntax errors. I still use them every day for test scaffolding and mechanical refactors, just not on code I cannot verify with a test suite.

---

## 3. Pass 3 Self-Audit Checklist

Before returning any humanized draft, check your own output against these five questions:

1. **Self-injected 2026 words?** Scan your rewrite for *genuinely*, *honestly*, *quietly*, *actually*, *cleanly*, *precisely*, *fundamentally*, *crucially*, *load-bearing*, *friction*, *heavy lifting*, *that said*, *to be clear*, *worth noting*.
2. **Self-injected structural reflexes?** Scan for *"Not X, it's Y"*, *"Here's the thing"*, *"The catch?"*, *"No X. No Y."*, or a punchy final one-liner moral.
3. **Punctuation health?** Did you leave natural variation (commas, parentheses, semicolons, occasional earned em dash), or flatten everything into choppy periods?
4. **Fact fidelity?** Compare every number, date, name, quote, and technical claim in your output against the input. Delete anything you invented.
5. **Register match?** Read the first and last sentences. Do they belong in the document's actual genre (docs, postmortem, memo, paper, essay)?
