# Blog proposal: agent memory, dreaming and search

Status: proposal for review, 2026-12-26. Target: one post of 1,200 to 1,500 words for enterprise readers, in the house style of CompFly's AgentDojo post: a concrete scenario first, paired before/after numbers, the cost next to every gain, caveats inline, a closing line that says how we measure.

Sources: our own decks (audit v2, 27 slides; audit v3; the Claude slides deck), `results/failure-analysis/REPORT.md`, `results/COMPUTE-B7.md`, and the four research notes in `research/`. `research/verification.md` overrides the other three where they disagree.

## The story in one sentence

Agent memory does two different jobs, teaching the agent how to work and letting it look up what happened before, and the debate about "dreaming vs search" goes away once you budget for each job separately.

## Angle

Two posts this month frame memory as a choice. Hatchery finds that an agent querying its raw event logs matches or beats specialised memory systems, and sketches a cache and index layered over the log. Letta's Dec 4 post ("Is trajectory search all you need for agent memory?") compares dreaming with trajectory search on this benchmark; we could not read it (403), and no public source gives its numbers, so the post cites its title and question only. Anthropic measured notes plus search above either alone. Our runs add one thing none of them published: a requirement-level audit of where each miss came from. The post uses that to reframe the question, not to add another leaderboard row.

## Threads it ties together

1. **Most misses were in the task, not missing from it.** In the original study (15 tasks, 10 conditions, 3 tries each, 450 attempts, 65 passed), 38 of the 57 requirements that ever failed were ones the task itself gives, and in every arm 20 to 27 of its 36 to 42 failed trials missed only such requirements. Most of these needed a search across files or mail, or a choice between conflicting sources. The share depends on the labels: pooled over arms it is 455 of 742 failed checks with the outcome-blind labels, 357 with the strict ones. Source: `results/failure-analysis/causal/out/stages.json`; REPORT.md 4.7 and the label-sensitivity table.
2. **In the notes arms, most of the rest never reached the writer.** For the 19 requirements the task does not give, the past runs fully held the information for 16. The note writer never saw it for 7, 14 and 7 of the 19 in its three runs, and the notes held it for 6, 1 and 6. When a note that fully covered a requirement was opened or pasted in, the requirement was met in 60 of 60 cases (42 opened, 18 pasted); this is two tasks and observational. Source: REPORT.md 4.2 and 4.5; audit v2 slides 10 to 15.
3. **Search vs dreaming, head to head.** Search 10/45, notes + search 8, notes (run 1) 7, no memory 6; a second no-memory run in the same week as the search arms scored 3. The other two notes runs scored 4 and 8. Even search vs the same-week no-memory run (10 vs 3) did not clear the bar set in advance (p = 0.078). Source: DOWNSTREAM.md; `results/official/summary-*.jsonl`.
4. **Memory did not detectably change test-time spend.** Input tokens per 45-trial set: 143M to 155M across the four arms; per task, search's ratio to the same-week no-memory run varies from 0.4 to 2.1. Writing one set of notes took 22 minutes and about 4% of one set's input tokens; one of the four writer runs timed out after 6 hours with no notes. The search index took 14 seconds and no model calls. Source: `results/COMPUTE-B7.md`.
5. **Finding the right note was not enough.** On the two release tasks, a fix to the notes index and the writer's instructions raised "opened the guide holding the rule" from 0 to 5 of 6, but whole-task passes on the six-task slice only from 0 to 2 of 18. Two of the three guides had the rule wrong, and the one with the right rule did not lead to the version bump. Source: `~/fm-extract-20261116/learnplus/slice/analysis-v1/slice-results-bfix.json`, to be written into DOWNSTREAM.md before the post cites it.
6. **We found no public number for this split.** We found no public source that reports how any enterprise divides spend between building memory offline and inference online. What exists says the online bill is mostly the agent reading context (OpenRouter, November 2026: 91% of agentic input tokens were cache reads, about 94 input tokens per output token), and that where a procedure is delivered matters (Elastic SOC: a method written into the prompt used 43k tokens per alert against 347k for one loading 14 skills on demand; 4 alerts, one run each). Source: `research/enterprise-split.md`, confirmed in `research/verification.md`.

## The claim the post makes

- **Spend offline compute on procedure**: where to look, which source wins a conflict, the conventions a team never writes down. That is what our in-task misses lacked, it changes slowly, and it can be checked.
- **Spend test-time compute on facts**: let the agent search the raw record instead of trusting a summary that guessed what would matter.
- **Tie them together**: procedural notes should tell the agent how to search, and every rule should point back to the runs it came from so the agent can check it.

We present this as a hypothesis with supporting evidence, not as a result. The supporting evidence: our audit split; Anthropic's notes + search 61% vs search 53% vs notes 48% (25 questions on one company's internal corpus); Hatchery's finding that notes help weaker models (+0.12 to +0.23 on CL-Bench) and not frontier ones; R²-Mem, which distils experience offline to guide memory search, and APEx, which uses procedural skills as priors for a deep-research planner. The opposing evidence, which the post states: our own notes + search (8) did not beat search (10); the writer matters a great deal (on the FrontierMemory leaderboard, the same task agent scores from 4.4% to 77.8% depending on which model wrote its notes, against 6.7% with none); persistent rules can reproduce their own errors (arXiv 2610.27406).

## Recommendation table the post would include

Rows are workflow families taken from industry and benchmark data (Menlo Ventures 2026, Anthropic Economic Index, LangChain, Google Cloud agent types, Huang et al. 2026). Columns are the properties the memory papers name as driving the choice: whether work recurs and queries are predictable, how fast facts change, and model strength. The value of each property per row is our reading; no source measures it per workflow. Eval generation is our own case, not a literature category. Details: `research/workflow-taxonomy.md`, `research/workflow-evidence.md`, checked in `research/workflow-verification.md` (which overrides the other two).

| Workflow | Same steps repeat? | Facts change? | Lean toward | Measured evidence (gain vs no memory, same paper) |
|---|---|---|---|---|
| Coding | Rarely | Per repo | Small distilled memory, plus more tries checked by tests | Distilled experience +3 to +17 pts (ReasoningBank, Agent KB); raw trajectories about 0 (Synapse, CTIM-Rover); sampling with a scorer +7 (Claude 4) |
| Customer support | Yes, policy-bound | Account facts | Procedure written ahead, plus search over the account | Distilled playbooks +6 to +16 pts (DAEDALUS on τ²-retail and AppWorld); similarity retrieval +8 to +21 for 4 to 8B models (MemComposer) |
| Back-office operations | Yes, private | Slowly | Procedure written ahead, validated per workflow | AutomationBench: ExpeL +10.9, but ReasoningBank and ACE fall below no memory (DAEDALUS reimplementations) |
| Research and knowledge QA | Varies | Slowly | Search and more compute; a wiki if questions repeat | Agent KB GAIA +6 to +9, none on the hardest level; token use explains 80% of BrowseComp variance (Anthropic, vendor) |
| Personal assistants | Little | Fast | Search over the raw record | Plain RAG 61.0 beats Mem0 53.6 on LongMemEval-S (LightMem, ICLR 2026) |
| Data and analytics | Partly | Schema stable | Search for strong models, notes for weaker ones | Hatchery CL-Bench (vendor): raw logs Opus +0.35, Haiku +0.08; wiki on top +0.13 to +0.23 weak, about 0 frontier |
| Security triage | Yes | Per incident | Procedure written ahead, not more compute | AmpUp ORCA (vendor, Haiku): notes 35% vs search 8% vs none 6%; more reasoning does not improve triage (arXiv 2612.08243) |
| Eval generation (our case) | Yes | Per agent tested | Procedure from past eval runs, plus search over past failures | Red teaming: AutoDAN-Turbo strategy library 57.7% ASR vs 22.8 to 33.1% (ICLR 2025); no study steers test generation with memory of past eval runs |

Results come from different papers, models and metrics, so compare within a row, not across rows. Most are on 2024 to 2025 models; the security, data and some support rows rest on vendor posts without variance.

## CompFly tie-in: eval generation

CompFly's agent simulation profiles an agent, generates scenarios, and turns failures into runtime rules. Its memory across runs today is drift comparison; learning happens within a run. None of the rivals we checked (LangSmith Engine, Braintrust Loop, Arize Alyx, Patronus Percival, Galileo, Giskard) uses consolidated memory of past eval runs to steer the next round of test generation; Patronus keeps memory of failures for debugging, and LangSmith names learning over time as a future direction. CompFly's side comes from its public pages (`research/compfly-blogs.md`), not from inside knowledge. That is the natural closing example: the eval generator is itself an agent that should keep procedural memory ("these attack families got through for tool-calling agents with retrieval") and search over past failures.

## Hybrid memory and the dreaming budget (research of 29 Dec)

Reports: `research/hybrid-mechanism.md`, `research/budget-split.md`, and the independent review `research/hybrid-budget-review.md`, which checked 13 of the key numbers against primary sources and wins where they disagree.

**Is "dream the procedure, search the facts, tuned to each other" a good idea?** Yes in direction, with three conditions.

- Notes plus search beats either alone when the notes are curated, gated or linked to their source runs: ExpeL (HotpotQA 28 none, 36 insights, 31 retrieval, 39 both), Anthropic's components post (wiki 48%, search 53%, both 61%, vendor), WikiTrace (79.5, 87.0, 90.2 with links back to source runs). Uncurated combined memory does worse than raw past runs in 7 of 9 settings (arXiv 2610.27406), which is what our arms showed (notes + search 8 of 45, search 10 of 45).
- Neither post is as adversarial as we framed it. Hatchery's Part 1 describes consolidated memory as a set of pointers into the raw log; its Part 2 gets its gains from search strategies found at test time and ends by asking whether those could be saved across tasks, which is our hypothesis. Letta's post still returns 403; second-hand summaries say it compared the two in separate arms.
- The best same-paper test of dream vs search cuts against dreaming: in "Scaling Proactive Compute" (arXiv 2612.00191), retrieval matched or beat the offline study at the same prompt size on 2 of 3 benchmarks. The same paper links bad dreams to test-time compute: with a small test-time budget the solver copied a planted wrong answer 71% of the time, with a large one 7%. A cheap executor needs a test-time floor if its memory can be wrong.

**Procedure steering search** has support only in question answering: T²-Cache (arXiv 2612.24730) gated procedure cards lift a Search-R1 agent from 25.1 to 32.0 with fewer tool calls; R²-Mem cuts search rounds 20%. Nobody has tested it on agentic tasks that draw on several sources. In our runs notes seemed to replace search (searched in 16 of 45 tries with notes, 21 of 45 without).

**Inside-task misses.** No paper splits misses into inside and outside the task. Single-sentence procedural rules help agents use information they already have (read after searching, name which source wins, check constraints first), but skills can also displace how the agent reads its inputs and suppress its own checks (arXiv 2607.22520). Our notes arms did not cut inside-task misses.

**Design rules the evidence supports:** write procedure as search-and-check steps, never answers; each rule says when it applies and links to its source runs; admit a rule only after a with/without test; keep the set small (about 30 or fewer); consolidate in batches over raw logs that are kept; use a strong writer. The SkillsBench line "self-generated skills give no benefit" is from its v1 to v3 and was dropped in v4; the leaderboard's Kimi self-dream (4.4% vs 6.7% with no memory) is the firmer evidence that a weak writer hurts.

**How much to spend on dreaming vs test-time compute.** No source measures this split by use case, harness and model, so we cannot give that table with numbers. What exists:

- The break-even rule: building memory pays when cost of build ÷ number of uses + test-time cost with memory < test-time cost without. This is the same amortisation as inference-aware model scaling (Sardana et al., arXiv 2401.00448). Measured break-evens: 2 to 11 tasks for a short offline study and 13 to 37 for a long one (2612.00191); about 10 queries per context for sleep-time compute (2504.13171). Our notes cost about 4% of one 45-try set and did not cut test-time tokens, so they can pay back only through more passes.
- Who writes matters more than how much is spent: leaderboard dream cost does not predict score ($96 for 13.3%, $0.77 for 26.7%). A strong writer with a cheap executor is the best-supported pattern (DAEDALUS +15.9 points with GPT-5.4 writing vs +6.9 with GPT-5.4-mini).
- Test-time compute pays where a cheap verifier exists (Snell et al., arXiv 2408.03314; repeated sampling, 2407.21787). Eval generation has one, which argues for test-time sampling.
- Harnesses publish cadence but not spend: Codex consolidates at startup after 6 idle hours, Devin about daily, unused memories expire after 30 to 90 days; Copilot checks each memory against the code when used rather than curating offline.
- A memory kept in the prompt prefix is nearly free to read under prompt caching, but each re-dream invalidates the cache; dream cadence has that cost too.

**CompFly eval generation: prior art and our proposal.** Fuzzers keep a minimized corpus of past inputs, consolidate it in cheap batches and replay it (ClusterFuzz, AFL++, Herrera et al. ISSTA 2021). Red-team strategy libraries help: AutoRedTeamer 0.69 vs 0.43 attack success with memory, ASTRA 71.9% to 48.5% without its library (average over 5 targets). Libraries transfer poorly to new targets (Rainbow about 50%; AgentVigil below baseline). Model-written evals (Perez et al. 2022), curiosity-driven red teaming and Anthropic's Bloom and Petri are the lab-side prior art. No tool or paper steers the next round of eval generation with memory of past eval runs.

Our proposal, structure only; every number in it is a starting guess to tune, not a measured value:
1. Three layers: the raw archive of every scenario and verdict, searched with no model; a minimized regression set of reproduced failures replayed each release; a gated library of attack strategies, agent-profile notes and search recipes, written by a strong model to a new store each time.
2. Build the library only for an agent that will be tested again many times; measure break-even in scenarios, not cycles.
3. Each cycle, keep a share of generation outside memory to avoid diversity collapse, a share replaying past failures, and the rest building on proven strategies; reallocate by bandit.
4. Dream again on a plateau in new failures per dollar, or on agent or model change.
5. Gates before a new library goes live: it still finds the old failures, finds new ones at least as cheaply as the old library and as a memory-free control, and its runtime rules do not raise false alarms on normal traffic. Use a fresh held-out slice each time, check derived rules with an adaptive memory-free attacker (12 defences reported near zero and fell to adaptive attacks, arXiv 2510.09023), size the gates with error bars, and guard the library against poisoning by the agent under test.
6. Strong model writes, cheap model generates, with a test-time floor for the cheap model.

The experiment that would turn the guesses into numbers: no memory vs archive search only vs all three layers, scored on new reproduced failures per dollar.

## Outline

| Section (about 1,300 words in all) | Words | Content | Figure |
|---|---|---|---|
| Hook | 100 | One FrontierMemory task: the agent had the answer in a mail thread and missed it; a note from a past run would not have helped | none |
| Takeaways box | 60 | Three bullets, each with a number | none |
| The argument everyone is having | 150 | Hatchery and Anthropic in three lines each; Letta's question by title only | none |
| What we measured | 150 | Four kinds of memory in plain words; same agent, same tasks | Fig 1 |
| Where the misses came from | 300 | Inside vs outside the task, per arm; in the notes arms the writer often never saw the evidence; complete notes worked when opened | Fig 2 |
| What it cost | 150 | Test-time spend not detectably changed; writing notes about 4% of one set, plus one failed 6-hour run | Fig 3 |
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
- any percentage of enterprise spend on memory vs inference (we found no source);
- Letta's "bad dreams" quote or its "dreaming beats search" claim as fact (both reach us only through a search-engine summary); the earlier decks' "up to 1.4x" is in the same position;
- pooled counts as headlines (455 of 742, 110 of 164): give them per arm or per distinct requirement, with the label caveat;
- that Anthropic found frontier models gain little from notes (its frontier model gained);
- that Elastic's result measures offline compute (both of its arms are human-written procedure);
- that nobody combines notes with search (Anthropic, ExpeL, WikiTrace, APEx and R²-Mem do; only the procedural-only, inside/outside framing is ours);
- that the low-effort leaderboard and Hatchery's max-effort runs are a controlled comparison (models and effort both differ).

Also keep our own caveats: one local 27B model as writer and agent; 45 trials per arm, and even 10 vs 3 passes did not clear the bar set in advance (p = 0.078); our corpus is FrontierMemory v1.1 (750 runs), Hatchery's is 800.

## Follow-up experiment

A follow-up run, not part of this post: a procedural-only dream (where to look, query templates, which source wins, each rule citing its source runs, no literal answers), alone and with search, scored on the same requirement grid with misses split inside and outside the task. Design in `research/hybrid-hypothesis.md` section D. It must be distinguished from WikiTrace (arXiv 2611.14320), R²-Mem (2605.13486) and APEx (2609.02253).

## Decisions for review

1. Is "two jobs, two budgets" the story, or should the post lead with the audit finding (most misses were in the task, not missing from it)?
2. Publish before or after Figure 2 is ready?
3. Is CompFly's eval-generation workflow the right closing example?
4. Byline and venue: CompFly blog, or a research note linked from it?
