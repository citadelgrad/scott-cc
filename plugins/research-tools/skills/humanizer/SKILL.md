---
name: humanizer
description: >-
  Use when editing or auditing text to remove AI writing patterns and make prose
  sound natural and human. Targets both 2025-2026 frontier model tells (Claude
  4.x, GPT-5.x, Gemini 2.5/3.x, and second-order "anti-AI" overcorrections like
  contrastive pivots, staccato fragments, performative casualness, and defensive
  hedging) and classic Wikipedia AI Cleanup patterns.
metadata:
  category: technique
  triggers:
  - text-humanization
  - ai-writing
  - de-slopify
  - make-readable
  - tone
---

# Humanizer: Remove AI Writing Patterns

Edit prose so it reads like a human wrote it for a real reader, not like an LLM optimizing for engagement or safety.

## Why Older Humanizers Miss Modern Models

Early AI detection focused on 2023-2024 vocabulary tells (*delve*, *tapestry*, *testament*, em-dash storms, "In today's fast-paced world"). Frontier models (Claude 4.x, GPT-5.x, o3/o4, Gemini 2.5/3.x) largely suppressed those obvious clichés.

What replaced them is harder to catch with a word ban:

1. **Syntactic and rhetorical reflexes.** Contrastive pivots (*"Not X, it's Y"*), staccato stacks (*"No fluff. No filler. Just results."*), setup-reversal hooks, rhetorical micro-questions (*"The catch?"*), and uniform 3-to-4-sentence "rectangle" paragraphs.
2. **RLHF defensive framing.** Preemptive lawyerly qualifiers (*"should not be confused with"*, *"does not inherently mean"*, *"that said"*, *"to be clear"*) inserted to hedge against overclaiming.
3. **Second-order "fake casual" slop.** Models trained or prompted to "sound human" overcorrect into performative sincerity (*genuinely*, *honestly*, *quietly*), staged conversational openers (*"Here's the thing:"*, *"Look,"*), dramatic one-line closers (*"Full stop."*, *"And honestly? That's the point."*), or flat, minimally punctuated prose after suppressing em dashes.

**The core mechanism of slop:** prose becomes simultaneously less specific and more dramatic. Concrete facts get smoothed into polished claims, then inflated with rhythm tricks to feel weighty. Fixing it requires cutting the reflex and keeping or restoring real specifics.

## Non-Negotiable Rules

1. **Never fabricate facts, quotes, names, or studies.** If the draft says *"industry observers note adoption is growing"*, do not invent *"a 2024 Stanford study"* or *"Mira, a staff engineer at a fintech startup."* Strip the empty attribution, tighten what the source actually supports, or insert a brief bracketed placeholder like `[add specific example or source]` for the author.
2. **Apply the density rule, not regex bans.** A single em dash, triad, or contrast used intentionally is normal human writing. Slop is clustering these devices across consecutive paragraphs.
3. **Preserve meaning, accuracy, and non-prose syntax.** Never alter code blocks, CLI flags, math minus signs, numeric ranges (`2024-2026`), URLs, markdown link targets, direct quotes, or exact domain terms.
4. **Match the target register.** Human voice is genre-dependent. Do not inject blogger casualness (*"I don't know how to feel about this one"*) into an RFC, postmortem, API doc, or executive brief.
5. **Audit your own rewrite.** Because you are an LLM, your first pass will often replace 2024 slop with 2026 slop (dropping an em dash and inserting *"Here's the thing"* or *"Not X. Just Y."*). Always run Pass 3 before replying.

---

## High-Signal Triage: Latest-Model Patterns (2025-2026)

Scan for these first. Full definitions, word lists, and before/after rewrites live in [references/pattern-catalog.md](references/pattern-catalog.md).

### A. Rhetorical & Syntactic Tells

| Pattern | What it looks like | Fix |
|---|---|---|
| **Negative parallelism & unsolicited reframing** | *"It's not just a linter; it's a workflow."* / *"Less about speed, more about clarity."* / *"You're not stuck; you're recalibrating."* | State what the thing is directly. Drop the strawman denial. |
| **Setup-reversal copy** | *"Four steps, and only one of them is yours."* / *"Everything about billing changed. Your invoice didn't."* / *"Ten features. Zero headaches."* | Explain the mechanism plainly without the ad-copy twist. |
| **Staccato stacks & dramatic fragments** | *"No bloat. No config. Just code."* / Standalone *"Full stop."*, *"Period."*, *"Except."*, *"Read that again."*, *"Let that sink in."* | Merge into a normal sentence with real content. |
| **Rhetorical Q&A & colon punchlines** | *"The result? Faster builds."* / *"The catch: permissions."* / *"The real problem? Nobody measured."* / *"Bottom line:"* | Fold the point into direct declarative prose. |
| **Anaphora & paired reveals** | *"It's about trust. It's about speed. It's about craft."* / *"On paper X. In practice Y."* / *"The good news... the bad news..."* | Say it once in plain structure. |
| **Uniform "rectangle" paragraphs** | Every paragraph has 3-4 medium sentences: topic sentence, elaboration, example, mini-summary. | Vary paragraph and sentence lengths to match idea weight. |
| **Defensive corrective framing** | *"should not be confused with"*, *"does not inherently establish"*, *"importantly, this doesn't mean"*, *"that said"*, *"to be clear"* | Delete unless the distinction actually prevents a reader mistake. |

### B. Fake-Casual & Second-Order Vocabulary

| Pattern | What to watch | Fix |
|---|---|---|
| **Performative authenticity & magic adverbs** | *genuinely*, *honestly*, *quietly*, *actually*, *fundamentally*, *deeply*, *simply*, *truly*, *arguably*, *notably*, *crucially*, *cleanly*, *precisely* | Delete the adverb; let the claim carry its own weight. |
| **Staged openers & permission bridges** | *"Here's the thing:"*, *"Here's what actually happens:"*, *"Here's the kicker:"*, *"Look,"*, *"Let's be honest:"*, *"Real talk:"*, *"Think of it as..."*, *"Which is to say,"* | Start directly with the point that follows the opener. |
| **Modern essay/tech clichés** | *load-bearing*, *does the heavy lifting*, *pulls double duty*, *earns its keep*, *moves the needle*, *the quiet part*, *friction*, *signal vs. noise*, *unlock*, generic *sharp/crisp/clean*, nominalizations (*facilitating the optimization of*) | Replace with the concrete action or exact technical mechanism. |
| **AI placeholder names** | *Mira*, *Maya*, *Elena*, *Marcus*, *Liam*, *Vance*, *Thorne*, *Chen*, *Kowalski* in synthetic scenarios | Flag or replace with realistic, varied, or role-based phrasing (e.g., *"an on-call engineer"*). |

### C. Structural & Punctuation Shifts

| Pattern | What to watch | Fix |
|---|---|---|
| **Flat em-dash overcorrection** | Newer models strip em dashes and fall back to choppy periods or colon spam, producing flat, minimally punctuated prose. | Use natural punctuation variety: commas, parentheses, semicolons, and an occasional earned em dash. |
| **Listicle-in-a-trench-coat & signposting** | Hidden outlines (*"First,... Second,... Third,..."*), meta-roadmaps (*"In this section, we'll explore..."*, *"Now that we've covered X..."*), bold-label bullets (`- **Speed:** ...`) where prose reads better. | Cut the scaffolding. Convert shallow bold-label bullets into compact prose or plain lists. |
| **One-line dramatic closers & packaged morals** | *"And that changes everything."*, *"That's the whole game."*, *"And honestly? That's the point."*, *"The future belongs to..."* | Stop when the argument or information finishes. |

### D. Classic Wikipedia AI Cleanup Patterns (Still Active)

Still catch these whenever they appear or cluster (see [references/pattern-catalog.md](references/pattern-catalog.md) Patterns 13-36 for examples):
- Significance inflation (*stands as a testament*, *pivotal moment*, *evolving landscape*)
- Trailing `-ing` commentary clauses (*...highlighting its importance*, *...ensuring seamless adoption*)
- Copula avoidance (*serves as*, *boasts*, *features* instead of *is*/*has*)
- Rule-of-three padding, false ranges (*from X to Y*), synonym cycling
- Promotional/tourism prose (*nestled*, *vibrant*, *breathtaking*, *rich heritage*)
- Vague attributions (*experts argue*, *observers note*), formulaic *"Challenges and Future Outlook"* arcs
- Chatbot artifacts (*"Great question!"*, *"I hope this helps!"*, *"You're absolutely right!"*), knowledge-cutoff hedges, filler phrases (*"in order to"*, *"due to the fact that"*), mechanical boldface, emoji bullet headers, Title Case Headings, curly quotes in plain-text/code-adjacent copy

---

## Model-Family Fingerprints

Identify which model likely drafted the text so you know what hides beneath clean grammar. Deep profiles and calibration examples live in [references/model-fingerprints.md](references/model-fingerprints.md).

| Source Model | Dominant Tells to Hunt |
|---|---|
| **Claude 4 / 4.5 / 4.6** | *genuinely / honestly / quietly*, *load-bearing*, *"Here's the thing"*, colon-punchline fragments (*"The catch: ..."*), self-interrupting parentheticals (*"(and yes, ...)"*), polite academic hedges (*"that said"*, *"to be fair"*, *"worth noting"*), tidy synthesis paragraphs. |
| **GPT-5 / 5.x & o3 / o4** | Staccato stacks (*"No X. No Y. Just Z."*), aggressive negative parallelism, setup-reversal hooks, rhetorical micro-questions (*"The result?"*, *"The tradeoff?"*), bold-colon micro-summaries, defensive corrective clauses (*"X does not mean Y"*), high-energy copywriter cadence. |
| **Gemini 2.5 / 3.x** | Encyclopedic textbook cadence, formal signposting (*"Crucially,"*, *"Ultimately,"*, *"In essence,"*, *"Furthermore,"*, *"By doing so,"*), colon-led taxonomy blocks, symmetrical pros/cons, explicit section previews and wrap-ups. |
| **Humanized / Prompted-Casual Drafts** | Overcorrections: forced folksiness, stacked single-sentence paragraphs, LinkedIn punchlines (*"Read that again."*, *"Full stop."*), zero punctuation variety after em-dash bans. |

---

## Register-Aware Voice Calibration

Removing tells leaves clean text, which can still feel sterile if it lacks a point of view appropriate to its genre. Calibrate to the register. If the user provides writing samples, a style guide, or a `TASTE.md`, match that voice over any generic default.

| Register | What Human Looks Like | What Fake-Human Looks Like |
|---|---|---|
| **Technical docs / README** | Direct, concrete, scannable. States prerequisites, behavior, and limits plainly. Repeats exact terms instead of cycling synonyms. | *"Let's dive in!"*, setup-reversal hero copy (*"Zero config. Infinite power."*), forced jokes. |
| **Engineering essay / postmortem** | Grounded in observed friction, specific trade-offs, honest unknowns, varied rhythm. First person fits naturally. | LinkedIn staccato, *"Here's the quiet part"*, bow-tied *"Lesson:"* endings, performative *"honestly"*. |
| **Executive memo / email** | Leads with the decision, risk, or ask. Short, asymmetrical paragraphs. Clear ownership and dates. | Throat-clearing context paragraphs, hedged *"could potentially be argued"*, upbeat closer. |
| **Academic / research** | Precise claims scoped to evidence, named citations, restrained tone. | Inflated significance (*"watershed moment"*), trailing `-ing` depth, weasel attributions. |
| **Marketing / landing copy** | Specific customer problem and verifiable product capability in plain language. | *"It's not just X; it's Y"*, *"Ten features. Zero headaches."*, *seamless/robust/vibrant* clusters. |

---

## Editing Process

Run all four passes in order. Do not skip Pass 3.

### Pass 0: Triage & Protect
- Identify the genre, audience, and intended tone. (If unclear and materially consequential, ask one concise question.)
- Note protected regions: code blocks, inline code, CLI flags, numbers, dates, quotes, links, proper nouns.
- Spot the dominant tell cluster (classic, Claude-style, GPT-style, Gemini-style, or over-humanized).

### Pass 1: Structural & Cadence Surgery
- Cut throat-clearing openers and staged bridges (*"Here's the thing"*, *"In today's..."*). Start on the actual claim or fact.
- Dissolve listicles-in-a-trench-coat, meta-signposting, and formulaic *"Challenges & Future Outlook"* arcs.
- Collapse negative parallelisms, setup-reversal hooks, staccato stacks, and rhetorical Q&A into direct sentences.
- Break uniform 3-4 sentence rectangle paragraphs so length follows thought weight.
- Cut dramatic one-line closers and bow-tied morals. End when the information ends.

### Pass 2: Lexical & Specificity Cleanup
- Cut performative adverbs (*genuinely*, *honestly*, *quietly*, *crucially*, *fundamentally*), defensive hedges (*that said*, *to be clear*, *does not inherently*), and classic AI vocabulary clusters.
- Replace copula avoidance (*serves as* -> *is*; *boasts* -> *has*) and trailing `-ing` commentary clauses.
- Keep concrete facts already in the source. Where slop hid a missing fact, compress plainly or flag `[add concrete detail]`; never invent facts.
- Normalize mechanical formatting (excessive boldface, emoji bullet headers, unnecessary bold-label lists).

### Pass 3: Anti-Overcorrection Self-Audit (Mandatory)
Re-read your draft aloud-style as a skeptical editor hunting for tells *you* just introduced:
- Did you insert *genuinely*, *honestly*, *quietly*, *actually*, *cleanly*, or *load-bearing*?
- Did you slip in *"Not X, it's Y"*, *"The catch?"*, *"Here's the thing"*, or a punchy one-line closer?
- Did removing em dashes leave flat, choppy sentences with monotonous punctuation?
- Did you invent any fact, metric, person, or citation not present in the original?
- Does the voice fit the target register rather than sounding like a generic Substack post?

Fix every hit before presenting the final text.

---

## Red Herrings (Do Not "Fix")

- **Clean grammar or zero typos.** Real editors use spell-check; do not inject artificial sloppiness or fake typos.
- **No contractions in formal writing.** House style and formal prose often avoid contractions.
- **One earned device.** A single well-placed em dash, contrast, or triad does not need removal.
- **Non-prose dashes.** Leave minus signs, CLI flags (`--strict`), numeric ranges, and Markdown table dividers untouched.
- **Exact technical repetition.** Repeating a defined term (*queue*, *lease*, *token*) is clarity, not repetition to "vary."
- **Automated AI-detector scores.** Commercial detectors false-positive heavily on clear prose; judge by human reading, not detector heuristics.

---

## Output Format

Provide:
1. **The rewritten text** (ready to paste, with no chatbot wrapper around it)
2. **A brief summary of changes** (optional, 3-6 bullets noting the main pattern clusters removed and any `[add ...]` placeholders where the original lacked specifics)

---

## Worked Example (Modern 2026 Draft)

**Before (realistic frontier-model draft: no "delve" or "tapestry", still unmistakably AI):**
> Here's the thing about migrating to monorepos: it's not just a tooling decision. It's a cultural shift.
>
> Teams often assume the hard part is setting up build caching. The real bottleneck? Dependency ownership. When forty services share one repository, a single breaking change quietly ripples through CI, underscoring the intricate relationship between velocity and stability. That said, this does not inherently mean monorepos fail at scale.
>
> What actually works is genuinely simple:
>
> - **Clear CODEOWNERS:** Assigns explicit review ownership so pull requests do not sit unowned.
> - **Strict build boundaries:** Enforces module contracts at compile time, ensuring teams cannot accidentally couple internal APIs.
> - **Fast affected-only CI:** Runs only the tests tied to changed packages, cutting wait times cleanly.
>
> No heroics. No sprawling wiki docs. Just load-bearing guardrails that do the heavy lifting while engineers ship.
>
> Because at the end of the day, tooling doesn't fix coordination. Clarity does. And honestly? That's the whole game.

**After (humanized: direct, natural rhythm, zero fabricated facts):**
> Migrating to a monorepo is as much an organizational problem as a tooling one.
>
> Most teams worry first about build caching, but dependency ownership is usually what breaks first. When forty services share one repository, a breaking change in a shared package can block CI for everyone else.
>
> Monorepos still work at scale if you put three basic guardrails in place:
>
> - Explicit `CODEOWNERS` rules so pull requests have a clear reviewer.
> - Compile-time module boundaries that prevent teams from importing internal APIs across packages.
> - Affected-only CI runs so engineers only wait on tests for packages they touched.
>
> Without those rules, a monorepo turns coordination problems into merge-queue bottlenecks.

**Changes made:**
- Cut staged opener (*"Here's the thing"*), negative parallelism (*"not just a tooling decision. It's a cultural shift."*), and rhetorical Q&A (*"The real bottleneck?"*).
- Removed fake-casual/modern-slop markers (*quietly*, *actually*, *genuinely*, *cleanly*, *load-bearing*, *do the heavy lifting*), defensive hedging (*"That said, this does not inherently mean..."*), and trailing `-ing` commentary (*"underscoring..."*, *"ensuring..."*).
- Collapsed the staccato stack (*"No heroics. No sprawling wiki docs."*) and cut the dramatic aphorism closer (*"Clarity does. And honestly? That's the whole game."*).
- Simplified bold-label bullets into plain bullets while preserving every original fact (forty services, build caching, `CODEOWNERS`, module boundaries, affected-only CI) without inventing new numbers or quotes.

---

## References

- [references/pattern-catalog.md](references/pattern-catalog.md) — Complete 36-pattern field guide covering 2025-2026 frontier tells and modernized Wikipedia AI Cleanup patterns with before/after rewrites.
- [references/model-fingerprints.md](references/model-fingerprints.md) — Detailed profiles for Claude 4.x, GPT-5.x/reasoning, Gemini 2.5/3.x, second-order overcorrections, and register calibration examples.

## Limitations

- Use this skill only when the task clearly involves editing, auditing, or rewriting prose to remove AI patterns.
- "Human-sounding" varies by genre, audience, and personal voice; request writing samples or style constraints when matching a specific author matters.
- Does not verify factual accuracy of claims already present in the source text (and will not invent missing facts).
- Stop and ask for clarification if the target register, audience, or editing scope (light polish vs. structural rewrite) is unclear.
