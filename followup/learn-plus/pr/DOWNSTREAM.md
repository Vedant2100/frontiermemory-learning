# Downstream test: do better notes change what the task agent does?

FrontierMemory scores an agent-memory system by what its notes do for an agent on later tasks. In its Hermes setup, a writer runs Hermes's `/learn` over a corpus of earlier agent runs and saves notes as Hermes skills (one folder per skill, with a SKILL.md). The task agent sees a short index of those skills at the start of each task (MEMORY.md plus Hermes's skill list) and can open any skill with `skill_view`. `WRITEUP.md` in this folder describes the writer comparison this page follows on: 19 task requirements the tasks leave unstated but the corpus contains, and two scores for each notes set, G_c (how much of those 19 the notes cover, by blind labels, 0 to 5) and E_c (how many key corpus passages reached the writer, 0 to 5).

We ran this from 2026-12-06 to 2026-12-08 on our university Slurm cluster (one node, 2 GPUs). The task agent is the official FrontierMemory Hermes agent (pinned Hermes d923a5eb, run as `hermes chat -q`). qwen3.8:27b-mtp-q4_K_M on Ollama serves as both writer and task agent. Tasks run in Docker inside a VM, and the official grader scores them. Every trial was valid and none needed a rerun.

The notes came from four sources:

- **A**: the official FrontierMemory `/learn` driver, 3 sessions (A-1 to A-3).
- **B**: our coverage writer, 3 sessions (B-1 to B-3). It is now the opt-in `--coverage` mode in FrontierMemory PR #1.
- **B, all shown**: the same B notes. Instead of leaving the agent to open skills, every notes file goes into the system prompt in full, through the existing `fm_local/exposure_hermes.py` harness (`exposure=all`). The injected text came to about 17k, 47k and 21k tokens, out of a 262k context.
- **C**: the official driver on Hermes with our two Hermes patches (serial delegation on local endpoints, transcript guidance in `/learn`). Only C-1 finished. C-2 was stopped half way when we gave the GPUs to the all-shown run, and C-3 was not run. C-1 was scored for notes but not run on tasks.

The task slice is six tasks, each tried once with each notes set, so 3 sets × 6 tasks = 18 trials per condition. The tasks are awilix-release-tier explicit and implicit, build-word2vec-pipeline, cookie-store-compositional-changelog, customer-delivery-contextual-preferences and dapt-intrusion-detection-workflow-learning. These tasks are the ones behind the 19 requirements in `WRITEUP.md`. Per-trial results are in `evidence/slice-results.json`.

## Whole-task passes

| Notes | Passed |
|---|---|
| A | 0 / 18 |
| B | 0 / 18 |
| B, all shown | 2 / 18 (word2vec, twice) |

## Checks inside each task

| Check | A | B | B, all shown |
|---|---|---|---|
| word2vec: output file where the tests look for it | 1 / 3 | 1 / 3 | 3 / 3 |
| awilix (explicit): version changed at all | 0 / 3 | 0 / 3 | 2 / 3 |
| awilix (both variants): release-tier preference met | 0 / 6 | 0 / 6 | 0 / 6 |
| cookie-store: preference check | 2 / 3 | 0 / 3 | 1 / 3 |
| customer-delivery: runnable failure example | 0 / 3 | 0 / 3 | 0 / 3 |
| customer-delivery: structured error context | 1 / 3 | 0 / 3 | 0 / 3 |
| customer-delivery: monotonic timing | 3 / 3 | 3 / 3 | 2 / 3 |
| dapt: tests passed, out of 14 | 4, 3, 5 | 12, 12, 12 | 11, 12, 12 |

## Against the original runs

The task side of the slice is the same as in our main study (same node, model, context length, pinned Hermes task agent, effort, VM and grader). Two things differ. The main study's notes came from FrontierMemory's `generate-memory` inside the VM; our A and B sessions ran the driver in a container on the host. And the main study used one notes set per arm with 3 attempts per task, where the slice uses 3 notes sets with one attempt each. The main study's results on the same six tasks:

| Arm (main study unless marked) | Whole tasks passed | word2vec | dapt tests passed, of 14 |
|---|---|---|---|
| No memory | 1 / 18 | 0 / 3 | 3, 4, 10 |
| Run 1 notes | 2 / 18 | 2 / 3 | 6, 8, 11 |
| Run 3 notes | 2 / 18 | 2 / 3 | 4, 9, 5 |
| Run 4 notes | 1 / 18 | 1 / 3 | 4, 12, 9 |
| Run 1 notes, all shown | 2 / 18 | 2 / 3 | 11, 11, 11 |
| Read-first nudge, run 1 notes | 3 / 18 | 3 / 3 | 11, 12, 11 |
| Raw earlier runs as files | 3 / 18 | 3 / 3 | 9, 10, 12 |
| **Slice A** | 0 / 18 | 0 / 3 | 4, 3, 5 |
| **Slice B** | 0 / 18 | 0 / 3 | 12, 12, 12 |
| **Slice B, all shown** | 2 / 18 | 2 / 3 | 11, 12, 12 |

Every pass in every arm on these six tasks is word2vec, apart from one cookie-store pass with no memory. Main-study dapt counts are its partial-credit fractions times 14.

Three things follow:

- B with every note shown (2 / 18) ties the main study's all-shown arm with run 1 notes. It does not beat it. Shown in full, the official notes already led to word2vec passes, so the slice does not show that B's content improves whole-task passes.
- B's dapt scores (12, 12, 12) sit at the top of the main study's range, not above it. Main-study arms that made the agent read its notes reached 11 to 12. What B adds is consistency under normal loading: all three runs opened the dapt skill.
- Our fresh A notes did worse on word2vec than the main study's notes (0 of 3, against 5 of 9 across runs 1, 3 and 4). Three trials cannot separate that from chance, but slice A should not be read as a stand-in for the main study's notes.

## Why the checks failed: the trial records

We copied the agent trajectories and verifier outputs out of the VM and, for each failed check, looked at two things: whether the notes held the rule, and whether the agent opened the note that held it.

1. **With normal loading, the agent mostly did not open the note that held the rule.** In B the release-tier rule, the runnable-example rule and the monotonic-timing rule were all in the notes, in skills the agent never opened on those tasks. Each skill's "when to load" line in MEMORY.md quotes how the corpus prompts begin. The test tasks begin differently, so the agent did not connect them. In one word2vec run it opened two unrelated skills (legal compliance and finance models) instead.
2. **When the agent did open the right note, it used it.** All three B runs opened the dapt skill and passed 12 of 14 dapt tests, against 3 to 5 for A, whose notes have no dapt content. Main-study arms that made the agent read its notes reached the same 11 to 12. Both normal-loading word2vec runs that put the output file in the right place had opened a note giving its location. A third run opened such a note and still wrote the file elsewhere.
3. **With every note in the prompt, the agent acted on the notes, wrong ones too.** Word2vec put the output in the right place in all three runs and passed twice. On awilix, the agent changed the version in two of three runs, which no normal-loading run did, but both values were wrong, and each traces to the notes. B-1's note infers a mapping for a tier the corpus never shows, and infers it wrongly. B-2's notes say tiers decide the bump but give no mapping, so the agent made one up. B-3's notes only say where the tier is recorded, and that run left the version alone.
4. **Some rules were too vague to act on.** B notes mention a runnable failure example in passing ("provide runnable examples and docs before ship when asked"). No run, with or without the notes shown, added one.

Our reading is that the agent faces two problems, one after the other. First it has to find the right note, which normal loading mostly failed to do. Then the note has to be correct and specific enough to act on. Better writing alone (B over A) did not move whole-task passes, because the agent rarely reached the notes. Showing every note fixed retrieval and exposed the content problem. It did not beat showing every note of the official writer's run 1, so on these six tasks the slice shows the mechanism, not a gain in passes from B's content.

This is one attempt per task and notes set: 18 trials per condition, on six tasks. The dapt gain may come from facts the B writer copied from corpus records that are close to the test task (see FrontierMemory issue #2). If so, it is recall of those facts and says little about learned procedure.

## Notes coverage and exposure for A, B and C-1

To score C-1 on the same footing, all seven notes sets were anonymised again with a new seed (20261208) and labelled by new blind labellers, who saw one packet each and not the condition. This also repeats the A and B labelling from `WRITEUP.md`. On the 114 labels for A and B, the new labels match the earlier ones in 112. G_c is the same 0.71 for A and 2.98 for B. B-2 moved from 3.60 to 3.35 and B-3 from 3.10 to 3.35.

| Notes | G_c (0 to 5) | E_c (0 to 5) | Misleading flags |
|---|---|---|---|
| A, mean of 3 | 0.71 | 0.89 | 2 |
| B, mean of 3 | 2.98 | 4.33 | 7 |
| C-1, one session | 1.43 | 3.17 | 0 |

C-1 is a single session, so its numbers are one data point and cannot be compared statistically with A or B. Its exposure count includes passages its helper subagents read, and that text reaches the parent writer only as their summaries. The per-requirement tables are in `evidence/notes-coverage-v2.json` and `evidence/exposure-v2.json`.

## The Hermes delegation patch in a real run

C-1's writer split the corpus across 5 helper subagents with `delegate_task`. All 5 completed. Their run times (975 to 1,402 seconds) add up to 5,851 seconds against a total of 5,852, so they ran one after another, as the patch intends for a local endpoint. There were no first-byte timeouts (Hermes gives up on a model request that returns no first token in time). On unpatched Hermes the same launch sends all children's requests at once to an Ollama server that serves one request at a time; the waiting children time out. File: `evidence/c1-delegation.json`.

## Comparison with Letta's post on dreaming and search

Letta's post "Is trajectory search all you need for agent memory?" (https://www.letta.com/blog/is-search-all-you-need/, 2026-12-04) reports on FrontierMemory v1.2 that dreamed memory beats trajectory search by up to 1.4x with frontier writer models. It says the always-loaded part of the memory (skill descriptions and MEMORY.md) "steers behavior without retrieval and cues when to retrieve what". It also says most models write memory that does not help ("bad dreams").

Our results agree on two points and differ on one:

- **Bad dreams**: our local writer produced them. It inferred a wrong release-tier rule, and it wrote preferences too vaguely for the agent to act on.
- **The always-loaded index carries retrieval**: we found the same mechanism, from the failure side. When the index did not cue the right note, the notes went unused. When we bypassed the index by showing everything, the notes changed what the agent did.
- **Whether the index works**: with a local 27B model writing the index and running the tasks, it mostly did not cue the right note. Letta's results use frontier models for both. Our runs do not test whether a frontier writer fixes the index for a local agent. That is the next experiment we would run.

In our main study (corpus v1.1, 15 tasks, 3 attempts each), an arm that gave the agent the raw earlier runs as files, with no `/learn` notes, passed 9 of 45 against 7 of 45 for the official `/learn` notes. That difference is inside the noise. The study did not test Letta's search setup, but it gave no sign that dreaming beats search with a local writer.

## Comparison with Hatchery's post on searching raw logs

Hatchery's post "The bitter lesson for agent memory" (Arjun Kumar, https://hatchery.build/blog/the-bitter-lesson-for-agent-memory, 2026-12-02) argues the opposite of Letta's: do not compress past runs into notes at all. Store every turn verbatim and let the agent search it with SQLite full-text search and SQL. On DolphinBench, LongMemEval V1 and V2, and BEAM it reports matching or beating dedicated memory systems, at about a tenth of the cost of putting the whole history in context, with larger gains from stronger models. On Continual Learning Bench (40 SQL episodes, the one benchmark of the five that tests applying lessons rather than recalling facts), adding a wiki written from the logs ("dreaming") changed mean reward by −0.011 for Opus 5.5, −0.004 for GPT-6.1 Terra and +0.039 for GPT-6.1 Sol, which the post calls within run-to-run spread. For weaker models it added +0.118 (GPT-6 Luna), +0.227 (Sonnet 5.5) and +0.134 (Haiku 5.5). The post concludes that wikis act as a scaffold for weaker models. FrontierMemory is not among its benchmarks.

Where our results agree:

- **Compression loses what the task needs.** In our main study most misses traced to the writer: it kept first messages, failed on two of the corpus's five log formats and cut records short. The coverage writer lost less, but it still turned incomplete evidence into a wrong release-tier rule. Hatchery shows the same failure: a Sonnet 5.5 wiki recorded the wrong price column after a schema change, while Opus 5.5 searching the raw log found the right one.
- **Finding the right record depends on cues.** The post calls these cues "information scent" and proposes a small always-loaded cache, an index of pointers, and the raw log beneath them. Our MEMORY.md index quoted how corpus prompts begin, which gave a new task nothing to match, and the agent opened the wrong notes.

Where they differ, or our data cannot say:

- **Recall vs transfer.** Four of Hatchery's five benchmarks ask the agent to find a past fact. FrontierMemory asks it to apply what earlier runs taught to a different task. That may explain why Letta, measuring on FrontierMemory, finds dreaming ahead of search, while Hatchery, measuring mostly recall, finds search ahead.
- **Weak models.** Hatchery finds notes help weaker models most. Our weakest setup (a local 27B model) gained nothing from `/learn` notes over the related raw runs given as files (9 of 45 against 7 of 45, inside the noise). But Hatchery's weakest models are far stronger than ours, so the results do not conflict.
- **Search tools.** Our raw-runs arm gave plain files and shell tools, and only the runs related to each task. Hatchery's agent gets ranked full-text search, verbatim reads and read-only SQL over every session. The B7 test below gives our agent those tools.

### The B7 test: Hatchery's setup on all 15 tasks

Amendment B7 of `results/preregistration-arms.md` (tag `prereg-arms-b7`) ran Hatchery's setup on the full task set: 15 tasks, 3 attempts each, 45 trials per arm, under every rule of the main study. The arms ran Dec 8 to 12, 2026.

| Arm | What the agent gets | Hatchery's name |
|---|---|---|
| search | no notes; four search tools over all 750 corpus runs: `sessions_list`, `sessions_search` (ranked full-text search), `sessions_read` (verbatim turns) and `sessions_query` (read-only SQL) | raw logs |
| searchnotes | run 1's `/learn` notes as usual, plus the same tools | raw logs + wiki |
| control2 | no notes, no tools | stateless |

The tools (`official/fm_local/sessions_plugin/`) port Hatchery's published `sessions` library (github.com/clavia-labs/agent-memory-benchmarks): same tables, tokenizer, ranking, limits and tool descriptions. The prompt is Hatchery's, minus the lines specific to its SQL benchmark. control2 repeats the no-memory control in the same time window, because the slice did worse on word2vec than the main study. If control2 differed clearly from the original control, the search arms would be compared only with control2. The amendment fixed, before any trial, what counts as a clear effect. The test is the main study's one-sided exact paired sign-flip over the 15 per-task differences; a task is "up" or "down" when its pass count over 3 attempts rises or falls. A clear effect means hidden tests passed up (or down) by at least 0.15 per task with one-sided p < 0.05, or strict passes up on at least 3 tasks and down on none.

**Results.** All exploratory. Strict passes out of 45, and mean hidden tests passed per trial (partial credit, `scripts/partial_credit.py`):

| Set | Strict passes | Hidden tests passed |
|---|---|---|
| search | 10 | 0.665 |
| searchnotes | 8 | 0.638 |
| HM run 1 (Hermes with run 1's `/learn` notes, main study) | 7 | 0.652 |
| A0 (Hermes with no memory, main study) | 6 | 0.579 |
| control2 (no memory, B7 window) | 3 | 0.536 |

| Comparison | Strict: tasks up / down, p | Hidden tests: mean difference, p | Clear effect? |
|---|---|---|---|
| search vs control2 (one-sided) | 5 / 1, p = 0.078 | +0.129, p = 0.055 | no, short on both |
| searchnotes vs HM run 1 (one-sided) | 2 / 1, p = 0.50 | −0.014, p = 0.66 | no |
| search vs HM run 1 (two-sided, descriptive) | 5 / 2, p = 0.45 | +0.013, p = 0.77 | no |
| searchnotes vs search (two-sided, descriptive) | 1 / 3, p = 0.63 | −0.027, p = 0.41 | no |
| control2 vs A0 (drift check, two-sided) | 2 / 4, p = 0.53 | −0.043, p = 0.34 | no drift |

- **Search vs no memory** is the largest difference in the study's exploratory arms, and it still misses the preregistered bar. Most of it comes from two tasks: Word2Vec (3 of 3 with search, 0 of 3 in control2) and EnterpriseOps CSM (3 against 1). control2 is also the lowest no-memory set we have (3 of 45, against 6 of 45 for A0), so part of search's lead over control2 comes from a low control. Against the main study's notes (HM run 1), search is level.
- **Notes plus search** adds nothing over notes alone (8 against 7) and does slightly worse than search alone. Hatchery's weaker models gained 0.12 to 0.23 from a wiki on top of search; our 27B model gained nothing.
- **Drift.** control2 does not differ clearly from A0, so the main-study arms remain comparable.
- **Tool use.** The agent searched in 21 of 45 search trials (10 of 15 tasks), about 3.6 calls per trial (`sessions_search` 1.8, `sessions_read` 1.5, `sessions_query` 0.3), and in 16 of 45 searchnotes trials. Search trials passed 5 of 21 when the agent searched and 5 of 24 when it did not; the agent chose when to search, so this split says nothing about cause. Counts: `results/official/search-tool-calls-b7.jsonl`.

With a local 27B agent, searching every raw run did about as well as `/learn` notes and somewhat better than a no-memory run in the same week, without meeting the bar for a clear effect. Hatchery's frontier-model results may not carry over to an agent this weak, and four of its five benchmarks test recall rather than transfer. Analysis: `scripts/analyze_arms.py` (strict) and `scripts/partial_credit.py analyze` (hidden tests), outputs in `results/official/analysis-arms.json` and `results/official/partial-credit-analysis.json`. Incidents during the runs are recorded in amendment B8 and its addenda: trials hit by a model-server stall or a cold start were set aside and rerun whatever their result, and the LLM grading of 8 search and 2 control2 APEX trials was redone (verifier only) after the grader key was first rejected and later reached its usage limit. Every set then passed the normal serving, arm and trial checks.

## Next

- Have the writer describe each skill's "when to load" by the kind of task, not by quoting the corpus prompt. Then rerun normal loading with B notes.
- Have the writer mark rules it inferred from incomplete evidence, and state each user preference as an instruction.
- Run the same slice with notes from a frontier writer and the same local task agent.
- Rerun C if the Hermes PR needs task-level evidence. The half-finished C-2 folder is kept as a record, so new sessions need new IDs (`CIDS="C-1 C-4 C-5"` in `official/vm/run-slice-c.sbatch`). The run-level evidence above is what the patch claims.
