# AI Writing Pattern Catalog (36 Patterns)

Field guide for identifying and rewriting both **2025-2026 frontier model tells** (Patterns 1-12) and **classic Wikipedia AI Cleanup patterns** (Patterns 13-36, updated for current model behavior).

Remember the **density rule**: one occurrence of a device can be intentional human writing. Flag and rewrite when patterns cluster, sound unearned, or replace concrete facts with rhetorical polish. Never invent facts, numbers, people, or citations when rewriting.

---

## Part I: Frontier Model Patterns (2025-2026)

These patterns dominate Claude 4.x, GPT-5.x, o3/o4, and Gemini 2.5/3.x outputs, including drafts explicitly prompted to "avoid AI clichés."

### 1. Negative Parallelism & Unsolicited Reframing

**Tells:** *"It's not just X; it's Y"*, *"It isn't X—it's Y"*, *"Not X, not Y, just Z"*, *"Less about X, more about Y"*, *"You aren't facing X; you're experiencing Y"*, *"X doesn't just Y. It Z."*

**Why modern models do it:** RLHF heavily rewards antithesis because it reads as analytical and decisive in isolation. Repeated across paragraphs, it feels manipulative and formulaic.

**Before:**
> This release isn't just a performance patch; it's a statement about how we think about latency. You're not fixing a slow query—you're reclaiming developer focus.

**After:**
> This release cuts p95 query latency from 420ms to 85ms by removing a full table scan on the events table. *(Or, if numbers are absent in the source: "This release fixes the slow query path that was stalling the dashboard.")*

---

### 2. Setup-Reversal Copy (Paraprosdokian)

**Tells:** *"Four steps, and only one of them is yours."*, *"Everything about billing changed. Your invoice didn't."*, *"Ten features. Zero headaches."*, *"A thousand integrations, and you'll only ever click one."*

**Why modern models do it:** Trained heavily on SaaS landing pages and viral LinkedIn/X hooks. Creates an artificial "clever copywriter" twist that erodes trust in technical or informational writing.

**Before:**
> Twelve config files. Zero clarity. Until you delete eleven of them.

**After:**
> Consolidating the twelve config files into one made the deployment settings easier to trace.

---

### 3. Staccato Stacks & Dramatic Fragments

**Tells:** Rapid-fire short declarative bursts (*"No fluff. No filler. Just execution."*), or standalone one-to-three-word pivot sentences (*"Full stop."*, *"Period."*, *"Except."*, *"Almost."*, *"Silence."*, *"Read that again."*, *"Let that sink in."*).

**Why modern models do it:** Used to simulate punchy pacing and break up dense paragraphs without risking complex syntax. Overused, it reads like a motivational speech or LinkedIn carousel.

**Before:**
> The migration failed. Twice. No alerts fired. No logs surfaced. Just a quiet 500 error in production. Full stop.

**After:**
> The migration failed twice with silent 500 errors in production because neither alerts nor error logs were wired to the new worker.

---

### 4. Rhetorical Micro-Questions & Colon-Punchline Fragments

**Tells:** *"The result? A faster pipeline."*, *"The catch? Permissions."*, *"The real problem? Nobody asked."*, *"The catch: rate limits."*, *"Short version:"*, *"Bottom line:"*, *"The twist:"*.

**Why modern models do it:** Mimics conversational explainer essays and newsletter cadence. Repeating Q&A fragments turns prose into a faux-interview with yourself.

**Before:**
> We switched the queue to Postgres. The result? Simpler ops. The catch? Vacuum tuning under burst load.

**After:**
> Switching the queue to Postgres simplified operations, though burst traffic now requires careful vacuum tuning.

---

### 5. Anaphora & Paired-Reveal Symmetry

**Tells:** Repeating sentence starts for oral rhythm (*"It's about speed. It's about trust. It's about craft."*), or mechanical binary pairs (*"On paper X. In practice Y."*, *"The good news is... The bad news is..."*, *"Half of people think X; the other half think Y."*).

**Why modern models do it:** Speechwriting rhetoric translates poorly into written prose, where readers can re-read without needing rhythmic hammering.

**Before:**
> On paper, the caching layer looks straightforward. In practice, invalidation causes subtle bugs. The good news is reads are fast. The bad news is stale data shows up for up to ten minutes.

**After:**
> The caching layer speeds up reads, but invalidation bugs leave stale data visible for up to ten minutes.

---

### 6. Uniform "Perfect Rectangle" Paragraphs

**Tells:** Every paragraph contains 3-4 medium-length sentences following the exact same micro-arc: topic sentence -> elaboration -> supporting example -> mini-conclusion.

**Why modern models do it:** Median token probability smooths out natural human rhythm. Human prose mixes brief 1-sentence observations with fuller explanations depending on what the idea actually needs.

**Fix:** Merge paragraphs that restate the same point, split overloaded ones, and cut repetitive mini-conclusions at the end of paragraphs.

---

### 7. Defensive Corrective Framing & RLHF Hyper-Hedging

**Tells:** *"should not be confused with"*, *"does not inherently mean/establish"*, *"importantly, this doesn't imply"*, *"treated as X rather than Y"*, *"that said,"*, *"to be fair,"*, *"to be clear,"*, *"it is worth noting that"*, *"it's important to remember"*.

**Why modern models do it:** Safety and truthfulness alignment penalizes unqualified statements, causing models to insert lawyerly disclaimers even when nobody would misread the sentence.

**Before:**
> That said, adopting typed schemas does not inherently guarantee zero runtime bugs, and it should not be confused with integration testing. To be clear, teams still need end-to-end checks.

**After:**
> Typed schemas catch contract drift early, but they do not replace end-to-end tests.

---

### 8. Performative Authenticity & Magic Adverbs

**Tells:** *genuinely*, *honestly*, *quietly*, *actually*, *fundamentally*, *deeply*, *simply*, *truly*, *arguably*, *notably*, *crucially*, *cleanly*, *precisely*, *roughly*, *plenty of*.

**Why modern models do it:** When older buzzwords (*delve*, *tapestry*) were penalized, models pivoted to adverbs that perform sincerity (*"I genuinely think"*, *"honestly"*) or understated gravity (*"quietly reshaping"*, *"cleanly separates"*).

**Before:**
> This tool quietly solves a genuinely frustrating problem by cleanly separating schema validation from transport logic. Honestly, it actually makes debugging fundamentally easier.

**After:**
> Separating schema validation from transport logic makes request failures easier to trace.

---

### 9. Staged Openers & Conversational Permission Bridges

**Tells:** *"Here's the thing:"*, *"Here's what actually happens:"*, *"Here's why it matters:"*, *"Here's the kicker:"*, *"Look,"*, *"Let's be honest:"*, *"Real talk:"*, *"Think of it as..."*, *"Which is to say,"*, *"Put simply,"*, *"At the end of the day,"*.

**Why modern models do it:** Models use throat-clearing frames to project friendly authority before stating a claim.

**Before:**
> Here's the thing about SQLite in production: let's be honest, most apps don't need distributed consensus. Put simply, a single node handles more traffic than people assume.

**After:**
> Most web apps do not need distributed consensus; a single SQLite node handles more write traffic than teams assume.

---

### 10. Modern Tech & Essay Cliché Metaphors (and Workslop Nominalizations)

**Tells:**
- **Overworked 2025-2026 metaphors:** *load-bearing*, *does the heavy lifting*, *pulls double duty*, *earns its keep*, *moves the needle*, *the quiet part*, *friction*, *signal vs. noise*, *unlock*, *guardrails*, generic *sharp / crisp / clean* as praise.
- **Abstract nominalizations:** turning plain verbs into heavy noun phrases (*"facilitating the optimization of"*, *"enabling the streamlining of"*, *"driving alignment across"*).

**Before:**
> The retry queue is load-bearing here—it does the heavy lifting of facilitating the stabilization of webhook delivery while keeping friction low.

**After:**
> The retry queue absorbs transient webhook failures so callers do not have to implement backoff themselves.

---

### 11. Flat Em-Dash Overcorrection & Punctuation Homogenization

**Tells:** After providers suppressed em dashes (which Wikipedia moved to *Historical indicators* for 2022-2025 models), newer outputs often overcorrect into flat, minimally punctuated prose: almost no parentheses or semicolons, just uniform periods or repetitive colons.

**Fix:** Do not swap every em dash for a period and leave choppy text. Use the punctuation the sentence actually calls for: commas for parenthetical asides, parentheses for brief secondary details, semicolons for closely linked clauses, and an occasional em dash when an abrupt break is earned.

---

### 12. One-Line Dramatic Closers, Packaged Morals, & AI Placeholder Names

**Tells:**
- **Dramatic closers:** *"And that changes everything."*, *"That's the whole game."*, *"And honestly? That's the point."*, *"The future belongs to builders who..."*, *"Only time will tell."*
- **Packaged morals:** Ending an essay or postmortem with a bolded *"The takeaway:"* or tidy aphorism.
- **AI placeholder names in hypothetical examples:** *Mira*, *Maya*, *Elena*, *Marcus*, *Liam*, *Vance*, *Thorne*, *Chen*, *Kowalski*, *Sarah from accounting*.

**Before:**
> Suppose Mira, a staff engineer at a fintech startup, deploys a schema change on Friday. When rollback fails, the team learns a hard lesson. Because in distributed systems, speed without safety isn't velocity. And honestly? That's the whole game.

**After:**
> If an engineer deploys a schema change on Friday and the rollback script has never been tested, recovery turns into manual SQL surgery. Test the down-migration in staging before merging.

---

## Part II: Classic Patterns (Wikipedia AI Cleanup, Modernized)

Adapted from `Wikipedia:Signs of AI writing` (WikiProject AI Cleanup). Many frontier models still emit these in longer drafts, summaries, marketing copy, and encyclopedic prose.

### Content Patterns

#### 13. Undue Emphasis on Significance, Legacy, and Broader Trends
**Watch for:** *stands/serves as*, *is a testament/reminder*, *vital/significant/crucial/pivotal/key role/moment*, *underscores/highlights its importance*, *reflects broader*, *ongoing/enduring/lasting legacy*, *setting the stage for*, *marking a shift*, *key turning point*, *evolving landscape*, *indelible mark*, *deeply rooted*.

**Before:**
> The Statistical Institute of Catalonia was officially established in 1989, marking a pivotal moment in the evolution of regional statistics in Spain as part of a broader movement to decentralize governance.

**After:**
> The Statistical Institute of Catalonia was established in 1989 to collect and publish regional statistics independently of Spain's national statistics office.

---

#### 14. Undue Emphasis on Notability and Media Name-Dropping
**Watch for:** *independent coverage*, *local/regional/national media outlets*, *written by a leading expert*, *active social media presence*, bare lists of prestigious publications without saying what they reported.

**Before:**
> Her work has been featured in The New York Times, BBC, Financial Times, and Wired, and she maintains an active online presence.

**After:**
> *(If the source contains the specific claim, state it; otherwise cut the name-dropping or ask the author which specific interview/report matters.)*
> In a 2024 New York Times interview, she argued that regulation should target deployment outcomes rather than model weights.

---

#### 15. Superficial Analyses with Trailing `-ing` Clauses
**Watch for:** sentence-ending participle clauses: *, highlighting...*, *, underscoring...*, *, emphasizing...*, *, ensuring...*, *, reflecting...*, *, symbolizing...*, *, contributing to...*, *, fostering...*, *, showcasing...*.

**Before:**
> The temple's blue, green, and gold palette resonates with regional nature, symbolizing Texas bluebonnets and the Gulf coast, reflecting the community's deep connection to the land.

**After:**
> The temple uses blue, green, and gold. The architect said those colors reference Texas bluebonnets and the Gulf coast.

---

#### 16. Promotional and Brochure-Like Language
**Watch for:** *boasts a*, *vibrant*, *rich (figurative)*, *profound*, *enhancing its*, *showcasing*, *exemplifies*, *commitment to*, *nestled*, *in the heart of*, *groundbreaking*, *renowned*, *breathtaking*, *must-visit*, *stunning*, *seamless*, *robust*.

**Before:**
> Nestled within the breathtaking Gonder region of Ethiopia, Alamata Raya Kobo stands as a vibrant town with a rich cultural heritage and stunning natural beauty.

**After:**
> Alamata Raya Kobo is a town in the Gonder region of Ethiopia, known for its weekly market and 18th-century church.

---

#### 17. Vague Attributions and Weasel Words
**Watch for:** *Industry reports suggest*, *Observers have cited*, *Experts argue*, *Some critics contend*, *Several sources note*.

**Before:**
> Experts believe the Haolai River plays a crucial role in the regional ecosystem, and conservationists have noted its unique characteristics.

**After:**
> *(Keep only verifiable claims from the source text; if no source is cited, flag it instead of fabricating one.)*
> The Haolai River supports several endemic fish species `[add citation]`.

---

#### 18. Formulaic "Challenges and Future Prospects" Arcs
**Watch for:** *"Despite its X, Y faces several challenges..."*, *"Despite these challenges, with ongoing initiatives, Y continues to thrive..."*, stock *"Challenges and Legacy"* / *"Future Outlook"* headings.

**Before:**
> Despite its industrial growth, Korattur faces challenges typical of urban areas, including traffic congestion and flooding. Despite these challenges, ongoing initiatives position the neighborhood to thrive.

**After:**
> Korattur has dealt with heavier traffic and seasonal flooding as industrial development expanded. `[Note specific mitigation project if present in source.]`

---

### Language & Grammar Patterns

#### 19. Classic AI Vocabulary Clusters
**Watch for (especially when 2+ co-occur):** *Additionally* (sentence-initial), *align with*, *crucial*, *delve*, *emphasizing*, *enduring*, *enhance*, *fostering*, *garner*, *harness*, *highlight (verb)*, *interplay*, *intricate/intricacies*, *key (adj.)*, *landscape (abstract)*, *leverage (verb)*, *multifaceted*, *myriad*, *navigate (abstract)*, *paramount*, *pivotal*, *plethora*, *realm*, *showcase*, *streamline*, *tapestry*, *testament*, *underscore*, *utilize*, *valuable*, *vibrant*.

**Before:**
> Additionally, an enduring testament to Italian colonial influence is the widespread adoption of pasta in the local culinary landscape, showcasing how these dishes have integrated into the traditional diet.

**After:**
> Pasta dishes, introduced during Italian colonization, remain common in Somali cooking, especially in the south.

---

#### 20. Copula Avoidance (Replacing "is" / "has")
**Watch for:** *serves as*, *stands as*, *functions as*, *marks a*, *represents a*, *boasts*, *features*, *offers*, *holds the distinction of being*.

**Before:**
> Gallery 825 serves as LAAA's exhibition space for contemporary art. It features four rooms and boasts over 3,000 square feet.

**After:**
> Gallery 825 is LAAA's exhibition space for contemporary art. It has four rooms totaling more than 3,000 square feet.

---

#### 21. Rule-of-Three Overuse
**Problem:** Reflexively grouping nouns, adjectives, or examples into symmetrical triads (*"fast, reliable, and scalable"*, *"innovation, inspiration, and industry insights"*), often padding the third item with vague filler.

**Before:**
> The conference features keynote talks, panel discussions, and networking opportunities, offering attendees innovation, inspiration, and actionable insights.

**After:**
> The conference runs two days of talks and panels, with open time for networking between sessions.

---

#### 22. Elegant Variation (Synonym Cycling)
**Problem:** Rotating synonyms for the same noun across adjacent sentences to avoid repeating a word, which creates ambiguity in technical or factual writing.

**Before:**
> The worker polls the queue. Once the consumer receives a job, the background processor validates the payload and the runner writes the result.

**After:**
> The worker polls the queue, validates each job's payload, and writes the result.

---

#### 23. False Ranges
**Problem:** Using *"from X to Y"* when X and Y are not endpoints of a real spectrum.

**Before:**
> The guide covers everything from local Docker setups to zero-trust governance, from prompt caching to executive buy-in.

**After:**
> The guide covers local Docker setups, prompt caching, and access-control policies.

---

### Style & Formatting Patterns

#### 24. Em Dash Overuse *(Wikipedia Historical Indicator: 2022-2025)*
**Problem:** Older and mid-generation models drop 10-20 em dashes (`—`) per page as universal clause hinges. Only applies to prose punctuation; never touch minus signs, CLI flags, numeric ranges, or table borders.

**Before:**
> The label is pushed by outside agencies—not by residents—and yet it persists—even in local policy briefs.

**After:**
> Outside agencies push the label rather than residents, yet it still appears in local policy briefs.

---

#### 25. Mechanical Overuse of Boldface
**Problem:** Bolding acronyms, buzzwords, or phrases mid-sentence without scannability logic.

**Before:**
> The team combines **OKRs (Objectives and Key Results)**, **KPIs (Key Performance Indicators)**, and tools like the **Business Model Canvas** to drive **cross-functional alignment**.

**After:**
> The team uses OKRs, KPIs, and the Business Model Canvas to track quarterly goals.

---

#### 26. Inline-Header Vertical Lists (`- **Label:** text`)
**Problem:** Defaulting to bold-label bullet lists for content that is shorter and clearer as prose or plain bullets.

**Before:**
> - **Speed:** The parser runs faster after removing reflection.
> - **Memory:** Peak allocation dropped by 40%.
> - **Safety:** All untrusted fields are now validated before decoding.

**After:**
> Removing reflection sped up the parser and cut peak memory by 40%. The decoder also now validates untrusted fields before parsing.

---

#### 27. Title Case in Headings (Where Sentence Case Fits)
**Problem:** Capitalizing every word in Markdown headings (*"## Strategic Negotiations And Global Partnerships"*), even when the surrounding doc uses sentence case. Match the document's existing heading convention; prefer sentence case by default.

---

#### 28. Emoji Decoration in Headings and Bullets
**Problem:** Prefixing headings or list items with stock icons (`🚀`, `🎯`, `✅`, `💡`, `🔥`).

**Before:**
> - 🚀 **Launch Phase:** The service ships in Q3.
> - 💡 **Key Insight:** Users abandoned the 5-step onboarding flow.
> - ✅ **Next Steps:** Cut onboarding to two screens.

**After:**
> The service ships in Q3. Because users abandoned the five-step onboarding flow, we are cutting it to two screens.

---

#### 29. Curly Quotation Marks in Plain-Text or Code-Adjacent Copy
**Problem:** Chat interfaces emit typographic curly quotes (`“...”`, `‘...’`) that clash with straight ASCII quotes (`"..."`, `'...'`) in Markdown, docs, and technical text (and break copy-pasted commands or JSON).

**Before:**
> Run `deploy --env “staging”` and verify the log says “ready”.

**After:**
> Run `deploy --env "staging"` and verify the log says "ready".

---

### Communication, Filler, & Conclusion Patterns

#### 30. Collaborative Chatbot Artifacts
**Watch for:** *"Great question!"*, *"Certainly!"*, *"Of course!"*, *"Here is an overview of..."*, *"I hope this helps!"*, *"Let me know if you'd like me to expand on..."*. Delete completely.

#### 31. Knowledge-Cutoff & Availability Disclaimers
**Watch for:** *"As of my last update..."*, *"While specific details are not extensively documented in readily available sources..."*, *"Based on available information..."*. State what is known plainly or flag what needs verification.

#### 32. Sycophantic / Servile Tone
**Watch for:** *"You're absolutely right!"*, *"That's an incisive observation!"*, *"What a thoughtful framing!"*. Reply directly to the substance.

#### 33. Formulaic Meta-Discourse & Policy Legalese
**Watch for:** Canned declarations of good faith or compliance (*"Going forward, I will ensure all contributions remain constructive, neutral, and policy-compliant"*). State the concrete change you will make instead.

#### 34. Wordy Filler Phrases
- *"In order to achieve this"* -> *"To do this"*
- *"Due to the fact that"* -> *"Because"*
- *"At this point in time"* -> *"Now"*
- *"In the event that"* -> *"If"*
- *"Has the ability to"* -> *"Can"*
- *"It is important to note that"* -> *(delete)*

#### 35. Stacked Hedging
**Before:** *"It could potentially possibly be argued that the rollout might have some effect on conversion."*
**After:** *"The rollout may affect conversion."*

#### 36. Generic Upbeat Conclusions
**Before:** *"The future looks bright as the team continues its journey toward excellence. Exciting times lie ahead."*
**After:** *"The team plans to open two regional offices next year."* *(Or simply end on the previous concrete paragraph.)*
