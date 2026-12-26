# Blog proposal: agent memory, dreaming and search

Status: proposal for review, 2026-12-26. Target: one post of 1,200 to 1,500 words for enterprise readers, in the house style of CompFly's AgentDojo post: a concrete scenario first, paired before/after numbers, the cost next to every gain, caveats inline, a closing line that says how we measure.

Sources: our own decks (audit v2, 27 slides; audit v3; the Claude slides deck), `results/failure-analysis/REPORT.md`, `results/COMPUTE-B7.md`, and the four research notes in `research/`. `research/verification.md` overrides the other three where they disagree.

## The story in one sentence

Agent memory does two different jobs, teaching the agent how to work and letting it look up what happened before, and the debate about "dreaming vs search" goes away once you budget for each job separately.

## Angle

The two loudest posts this month disagree. Hatchery says search over raw logs is all you need. Letta says consolidated notes ("dreaming") beat search when a strong model writes them. Anthropic's own measurements say notes plus search beat either. Our runs sit in the middle of that argument with data none of them has: a requirement-level audit of where each miss came from, and the compute each approach cost. The post uses that data to reframe the question, not to add a fourth leaderboard row.

## Threads it ties together

1. **Most misses were not memory problems.** In the original study (15 tasks, 10 kinds of memory, 3 tries, 450 attempts, 65 passed), 455 of the 742 missed checks needed information already inside the task; 268 of those needed a search across files or mail, or a choice between conflicting sources. Source: audit v2 slides 3 and 4; REPORT.md 4.7.
2. **The rest were lost before retrieval.** The past runs held what most of the 287 other misses needed, but where we could trace it, the note writer never saw the evidence (110 of the 164 misses in notes arms). When a complete note reached the agent, the check passed 42 of 42 times. Source: audit v2 slides 10 to 15.
3. **Search vs dreaming, head to head.** Search 10/45, notes + search 8, notes 7, no memory 6 (3 on a later rerun). No difference is statistically clear. Source: Claude slides deck, results slide.
4. **Neither changed what the agent spends at test time.** Input tokens per 45-trial set: 143M to 155M across the four arms. Writing one set of notes took 22 minutes and about 4% of one set's input tokens; the search index took no model calls at all. Source: `results/COMPUTE-B7.md`.
5. **Better notes alone did not help, because the agent did not open the right note.** Fixing the index raised "opened the right guide" from 0 to 5 of 6, but passes only from 0 to 2 of 18; the guides themselves got the rule wrong. This is Letta's "bad dreams" in our own data. Source: deck slides "bug" and "why".
6. **The market has no number for this split.** No public source reports how any enterprise divides spend between building memory offline and inference online. What exists says the online bill is mostly the agent reading context (OpenRouter: 91% of agentic input tokens are cache reads, about 94 input tokens per output token), and that procedure baked in ahead of time cuts online reading (Elastic SOC: 43k vs 347k tokens per alert). Source: `research/enterprise-split.md`, confirmed in `research/verification.md`.

## The claim the post makes

- **Spend offline compute on procedure**: where to look, which source wins a conflict, the conventions a team never writes down. That is what our in-task misses lacked, it changes slowly, and it can be checked.
- **Spend test-time compute on facts**: let the agent search the raw record instead of trusting a summary that guessed what would matter.
- **Tie them together**: procedural notes should tell the agent how to search, and every rule should point back to the runs it came from so the agent can check it.

We present this as a hypothesis with supporting evidence, not as a result. The supporting evidence: our audit split; Anthropic's notes + search 61% vs search 53% vs notes 48%; Hatchery's finding that notes help weaker models (+0.12 to +0.23 on CL-Bench) and not frontier ones; R²-Mem and APEx, which use distilled experience to guide search. The opposing evidence, which the post states: our own notes + search (8) did worse than search (10); weak writers produce bad notes (FrontierMemory leaderboard: a model's self-written memory scored 4.4% against 6.7% with none); persistent rules can reproduce their own errors (arXiv 2610.27406).

## Recommendation table the post would include

A first cut, to be argued in review. Every row has to cite a source or our data, or be marked as our proposal.

| Situation | Lean toward | Why |
|---|---|---|
| High volume, repeated procedure, cheaper model (support, alert triage) | Offline procedure, written by a strong model, gated by an eval | Procedure repeats, so it amortises; Elastic and support vendors already do this |
| Frontier model, open-ended work (coding agents) | Raw-log search, small injected memory | Frontier models gain little from notes (Hatchery, Anthropic) |
| Facts that change (accounts, tickets, prices) | Search over the record | Summaries go stale; keep the raw store |
| Eval generation (CompFly's workflow) | Procedural memory of past eval runs, plus search over past failing cases | No vendor does this yet (see below) |

## CompFly tie-in: eval generation

CompFly's agent simulation profiles an agent, generates scenarios, and turns failures into runtime rules. Its memory across runs today is drift comparison; learning happens within a run. None of the rivals we checked (LangSmith Engine, Braintrust Loop, Arize Alyx, Patronus Percival, Galileo, Giskard) uses consolidated memory of past eval runs to steer the next round of test generation. That is the natural closing example: the eval generator is itself an agent that should keep procedural memory ("these attack families got through for tool-calling agents with retrieval") and search over past failures. Open question for the author: what "UCR" refers to in the request; it does not appear anywhere on CompFly's site.

## Outline

| Section (about 1,300 words in all) | Words | Content | Figure |
|---|---|---|---|
| Hook | 100 | One FrontierMemory task: the agent had the answer in a mail thread and missed it; a note from a past run would not have helped | none |
| Takeaways box | 60 | Three bullets, each with a number | none |
| The argument everyone is having | 150 | Hatchery vs Letta vs Anthropic in three lines each | none |
| What we measured | 150 | Four kinds of memory in plain words; same agent, same tasks | Fig 1 |
| Where the misses came from | 300 | Inside vs outside the task; the writer never saw the evidence; complete notes worked | Fig 2 |
| What it cost | 150 | Test-time spend unchanged; dreaming about 4% of one set | Fig 3 |
| Two jobs, two budgets | 250 | The claim, with the evidence for and against | none |
| What to do with it | 150 | The recommendation table; the eval-generation example | Table |
| How we measure | 40 | Closing line | none |

## Figures

| # | Figure | Status |
|---|---|---|
| 1 | The four kinds of memory around one agent | Exists: deck "arms" slide; redraw for the blog |
| 2 | Missed checks by arm, split inside / outside the task, old arms next to search and notes + search | **Pending.** Needs the per-check results of the three December arms; pull job queued until the cluster node is back (task 2 of the request) |
| 3 | Test-time tokens per arm next to the one-off cost of writing notes | New; numbers in `results/COMPUTE-B7.md` |
| 4 (optional) | Where the outside-task misses stopped | Exists: `results/failure-analysis/figures/v2/fig6-where-information-stopped.png` |

## Claims the post must not make

Taken from `research/verification.md`, section 3. The main ones:
- any number from Letta's Dec 4 post (we could not read it; no public source gives its numbers);
- any percentage of enterprise spend on memory vs inference (no source exists);
- that nobody combines notes with search (Anthropic, ExpeL, WikiTrace, APEx and R²-Mem do; only the procedural-only, inside/outside framing is ours);
- that the low-effort leaderboard and Hatchery's max-effort runs are a controlled comparison (models and effort both differ).

Also keep our own caveats: one local 27B model as writer and agent; 45 trials per arm, so differences of 2 to 4 passes are noise; our corpus is FrontierMemory v1.1 (750 runs), Hatchery's is 800.

## Follow-up experiment

A follow-up run, not part of this post: a procedural-only dream (where to look, query templates, which source wins, each rule citing its source runs, no literal answers), alone and with search, scored on the same requirement grid with misses split inside and outside the task. Design in `research/hybrid-hypothesis.md` section D. It must be distinguished from WikiTrace (arXiv 2611.14320), R²-Mem (2605.13486) and APEx (2609.02253).

## Decisions for review

1. Is "two jobs, two budgets" the story, or should the post lead with the audit finding (most misses were inside the task)?
2. Publish before or after Figure 2 is ready?
3. Is CompFly's eval-generation workflow the right closing example, and what is UCR?
4. Byline and venue: CompFly blog, or a research note linked from it?
