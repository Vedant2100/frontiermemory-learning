# Preregistration: exploratory arms after the main study (draft, 2026-11-06)

**Status: draft for the user's review. No arm may run until this file is approved and its commit is tagged `prereg-arms`;
`official/vm/next-study-3.sh` refuses to start without that tag.** Designs, sources and worked examples:
`results/arm-designs.md`. These arms are exploratory. None changes, replaces or is pooled with the preregistered study
(`results/preregistration-v2.md`, amendments A1–A4), whose primary test stays as registered.

## What stays exactly as in the main study

Everything not listed under an arm's "changes" below:
- **Pipeline and settings:**
  - official `frontier-memory` commands (`generate-memory`, `run-tasks`, `score`, `bundle`) at commit `9af28c2f`, Harbor 0.24.0;
  - the 15 released tasks, 3 attempts each;
  - official per-task limits, timeout multiplier 1.0, one trial at a time;
  - the local model `qwen3.8:27b-mtp-q4_K_M` (context 262,144) behind the same relay, with requested effort `max`;
  - Hermes watchdog settings (D100) and the Docker-in-KVM guest;
  - the APEX judge (Claude Opus 5.5, verifier-side only, judge key never in an agent's environment);
  - the 6 h generation limit.
- **Set mechanics:** each arm's set script is derived from `official/vm/run-set-v1.sbatch` by exact replacements (`official/vm/derive_arm.py`). So resume, the rerun of no-reward trials, scoring, summary, key audit and the per-set audit are the same code as in the counted sets.
- **Checks after every set:** the same serving check (`check-serving.py`) and trial check, plus the arm check (`official/fm_local/arm_check.py`), which confirms from each trial's saved system prompt and the harness report that the arm was applied.

## Fidelity to the official protocol

Every arm uses the official commands and the documented `--harness module:Class` hook (`frontiermemory/docs/submitting-a-harness.md`). Each arm departs from `frontiermemory/docs/rules.md` in exactly the way listed here, and nowhere else.

| Arm | Within the official rules? | Departure |
|---|---|---|
| Generator | Yes: a custom memory-generation harness is what the rules allow ("The memory generation model is your choice") | Only the local model, as in the main study |
| C0/CM, K0/KM | Yes: the repo's fixed Codex and Claude Code task agents | Local model routing only (as Hermes in the main study). Codex gets a custom provider entry so its 300 s stream idle limit becomes 900 s, matching D100 |
| Read-first, scoped, cue, categorized | No: they change the fixed task agent's memory loading | That loading change is the treatment |
| Placebo | No: its memory does not come from a generation run | Control for content |
| Raw corpus, evidence | No: the agent reads corpus files instead of generated memory | That is the treatment; it gives the task agent the gated corpus |
| Recency a/b | No: the corpus digest differs from the release | A perturbed corpus copy is the treatment; no task trials |

Unlike a leaderboard submission (three runs, each with fresh memory), each arm is one 45-trial set on one memory: HM run 1's generation, or the arm's own single generation. So an arm's effect is measured for one memory. That limit is stated with every result.

## Arms, in run order (most promising first)

The comparator is "vs HM1" where the arm keeps run 1's memory content, and "vs A0" otherwise. The test is the main study's one-sided exact paired sign-flip over the 15 task-level pass-rate differences, with a 95 % interval by test inversion (`scripts/analyze_arms.py`). Every result is labelled exploratory. With 15 tasks, p < .05 needs at least 5 tasks moving one way and none the other; a null is not evidence of no effect.

| # | Arm | Changes | Comparator | Exploratory hypothesis (one-sided) |
|---|---|---|---|---|
| 1 | Placebo | Memory replaced by a size- and shape-matched placebo (`build_placebo.py`): same files and bytes, neutral names, public-domain text | vs HM1 and A0 | HM1 > placebo; placebo ≈ A0 |
| 2 | Read-first | HM plus one fixed sentence asking the agent to check its saved memory before starting | vs HM1 | Read-first > HM1; memory opened in more trials |
| 3 | Cue | Nothing shown at start. The fm-cue plugin appends a skill to a tool result when the call shares ≥ 2 non-generic terms with the skill's name and description, once per skill | vs HM1 | Cue > HM1 |
| 4 | Scoped (BM25) | Skills index holds the top 3 skills by Okapi BM25 (k1 1.2, b 0.75) between the task instruction and each SKILL.md; the full memory stays on disk | vs HM1 | Scoped > HM1 |
| 5 | Evidence | No generated memory; the task's related corpus runs (the coverage relation in `results/recency-check.json`) as files, with a one-line pointer; tasks with none get nothing | vs A0 (and HM1 for reference) | Evidence > A0 |
| 6 | Raw corpus | As evidence, but all 750 corpus runs | vs A0 (and HM1) | Raw > A0 |
| 7 | Generator | One fresh generation with three fixed, cited rules added to the official learn request (`generator_hermes.py`); HM delivery | vs A0 and HM1 | Generator > HM1 |
| 8–9 | C0, CM | Codex task agent, without and with HM1's memory; needs its own full gate first | CM vs C0 | CM > C0 |
| 10–11 | K0, KM | Claude Code task agent, likewise | KM vs K0 | KM > K0 |
| 12–13 | Recency a, b | Generation only, on a corpus copy with 7 injected stale/current fact pairs (`build_recency_corpus.py`); b swaps the two host files' names | Probe counts, a vs b | Current-only exceeds stale-only. Descriptive; no task trials, no test |
| 14 | Categorized | HM's memory skills indexed under three fixed categories (Hermes's own category headings) | vs HM1 | No direction claimed; likely null at about 10 skills |

Also reported (no new runs):
- **Dose, post hoc:** pass rate by how much memory was shown at start. E-none and cue show none; then scoped, HM1 and categorized, read-first, and E-all. Descriptive only.
- **Memory opened:** per arm (`scripts/memory_access.py`), and the cue plugin's activations and insertions.
- **Cross-harness differences** (C0 vs A0, K0 vs A0): descriptive only, with no test, because harness and loading rule are confounded.

## Gates and checks before counting

- **Effort probe, once, before any arm** (`official/vm/effort_probe.py`, run by `effort-check.sh`):
  - It sends the server the effort settings each harness sends and reports status and reasoning size.
  - It is reported, not a pass/fail condition, except that a refused Responses setting (Hermes "xhigh", Codex "max") is flagged.
- **Recommended first:** `STAGE=checks`, which runs only the effort probe, the harness gates and every end-to-end check (about a day), before the counted sets.
- **End-to-end check per arm:** one uncounted Word2Vec attempt (`E2E=1`) that must pass the arm check, the serving check and the trial check. For the cue arm it must show the plugin ran (`hook_calls ≥ 1`); the number of insertions is reported, not required.
- **Codex and Claude Code:** before C0/CM or K0/KM, a full uncounted gate as in gate 2 (`next-gate-harness.sh`): memory customer delivery plus one APEX task, then no-memory awilix-implicit to its full limit. It must show:
  - serving ok with keepalives;
  - every trial valid on its first round;
  - the judge completed;
  - the harness's own API path at the relay (`/v1/responses` or `/v1/messages`).
  - If Claude Code needs a translation proxy, stop and ask.
- **Model unavailability for Codex and Claude Code:** detected by the serving check (client closes, upstream errors, max-wait drops), because the Hermes text marker does not exist for them.
- **Placebo:** built once (`fm-mem-placebo`), and only used if every file matches its source's byte length and the skill counts match.
- **Generator:** the arm check confirms the generation used the arm's request.
- **Recency corpus:** used only with ≥ 6 facts and every file accounted for. The probe needs the generation to be valid.

## Rules carried over unchanged

- No-reward trials are rerun and not counted.
- An incomplete APEX judge is regraded before the set is accepted.
- No outcome-based exclusions, stopping or reordering.
- A failed generation (NO_VALID_MEMORY) is reported and its trials are not run.
- Any infrastructure stop keeps the finished sets and reports the shortfall.

## Order, time and compute

- **When it runs:** after the main study's job ends, in a new held job (`sbatch --dependency=singleton official/vm/run-arms.sbatch`), with the same 2 GPUs and node.
- **Estimated time:** about 13–14 h per 45-trial set, giving about 8 days for all arms. That is 12 task sets, 2 gates, 14 end-to-end checks, and 3 generations of up to 6 h.
- **Partial runs:** `ARMS="..."` runs a subset, still in this order.

## Not decided here

- Whether to run all arms or a subset, and whether any of them goes in the FORGE paper. Main-study results come first.
- The open main-study item, whether Ollama applies the requested effort, applies equally to every arm.

## Approval record

- Arms preregistration: **approved by the user, 2026-11-06** ("Do it.", with the order below).
- Order change before approval (main study amendment A5): the main study's none-shown exposure arm runs here, after
  read-first and before cue, as cue's control; its design and analysis are those of A2. All shown runs in the main job, after run 4.
- Runs in the main study's held allocation right after all shown (`next-study-2.sh` hands over), so the GPUs are never released between.
- `prereg-arms` tag: **created with this commit**.
- First arm trial: **not run**.

## Amendment B1 (2026-11-06, before any arm trial)

**Change (user decision):** the Codex (C0, CM) and Claude Code (K0, KM) arms, and their gates, move to a separate study on a
second GPU machine, run from a fresh clone of `main` with its own gate, its own no-memory control and its own HM1 generation.
They are not run on this cluster. Their designs, checks and tests are unchanged.

**Why:** the second machine is idle, while this cluster's job ends on Nov 17. The harness pairs compare within the harness
(CM vs C0, KM vs K0), so they don't need this cluster's numbers. The two machines' numbers are never compared: the hardware
differs.

**Order here:** placebo, read-first, exposure-none (A5), cue, scoped, evidence, raw corpus, generator, recency a/b, categorized.

## Amendment B2 (2026-11-06, before any arm trial)

**Changes (user decisions):**
- **Fast track:** placebo and read-first run first, right after the main study's run 3 and before its run 4 (main study amendment A6). Their designs, checks and comparators (vs HM1, and vs A0 for placebo) are unchanged.
- **Recency a/b moves to the second machine,** and runs there first after its gate. It is generation-only and needs no baseline, so it is self-contained there.

**Order here, then:** placebo, read-first; [main study: run 4, all-shown]; exposure-none, cue, scoped, evidence, raw corpus, generator, categorized.

## Amendment B3 (2026-11-06 16:30, during the placebo set, before its result)

**What happened:** D122. From 14:49 to about 15:57 Ollama served nothing (a runner hang); the server was restarted by hand.
The trial running then (placebo, APEX seat surplus) stalled for about 70 minutes.

**Rule, fixed now, before the placebo set's result:**
- Every placebo trial whose agent ran at any time in the window 2026-11-06 14:49:00 to 15:58:30 (Pacific) is an
  infrastructure casualty. It is set aside (kept, in `fm-tasks-arm-placebo.incident-d122/`) and rerun, **whatever its
  result**, through the same resume path as the official no-reward rerun.
- Serving faults inside that window, and only those, are excused (`check-serving.py --incidents
  official/vm/serving-incidents.json`). The rerun itself must pass the normal checks with nothing excused.
- The set's own end-of-set check stays strict, so it stops as designed; `official/vm/next-recover-d122.sh`, queued in the
  hold, then applies this rule and continues the study. Any other stop reason: it does nothing and the job holds.

## Amendment B4 (2026-11-08, before any scoped or categorized trial)

**Change (user decision, "Skip em"):** the **scoped** and **categorized** arms are not run. They are reported as not run, with this reason.

**Why, found before either arm ran (D134):** every Hermes generation we have (runs 1, 3, 4 and the second gate) exports exactly one skill,
one SKILL.md plus 5 to 12 supporting files. Scoped keeps the top 3 skills for each task, which is that one skill, the same as ordinary
memory; categorized files the skills under category folders, which is that one skill in one folder. On the real run 1 memory both builders
produce one skill. Neither arm can differ from the HM run 1 arm, so running them would cost about 14 hours each and test nothing.
This is a design fact about the memory format, known without any result of either arm.

**Order now:** placebo, read-first, none-shown, cue, evidence, raw, generator (the rest of A5/B2 is unchanged). The free job time is left unused.
The preregistered test, the secondary outcomes and every other arm's rules are unchanged.

## Amendment B5 (2026-11-09 16:40, during the none-shown set, before any trial of cue, evidence, raw, generator, K0, KM or recency)

**1. All-shown stalls (D136), the B3 rule applied again.** From 23:44 on Nov 8, Ollama's request layer repeatedly held
calls for 15 to 30 minutes with the model idle. Nine windows, built from the relay's own stall records
(`official/vm/serving-incidents-d136.json`), cover every abort, 5xx, max-wait drop and superseded call of the set; outside
them the set's serving check passes (0 aborts, 17 of 17 closes at an agent's end). Every all-shown trial whose agent ran in
a window, 10 trials, is an infrastructure casualty: set aside (kept, in `fm-tasks-exposure-all.incident-d136/`) and rerun,
**whatever its result**, through the same resume path as the official no-reward rerun. The rerun must pass the normal checks
with nothing excused. The set-aside list is fixed now: automationbench sales partnership, awilix explicit, awilix
implicit, Word2Vec, cattrs, cookie store, customer delivery, DAPT, EnterpriseOps CSM, EnterpriseOps teams (all 10 ended
AgentTimeoutError; 0 of them passed).

**2. Arms not run (user decision, Nov 9, on the time left and each arm's value; no result of any of them exists).**
- **cue** is not run: read-first already raised memory opens from 15 to 27 of 45 with no score change, so a cue that
  delivers the same skill earlier tests a lever already shown to be weak here.
- **raw** is not run: 750 corpus files (235 MB) are far beyond what the 27B agent can search in its time limits; evidence
  (the related past runs given directly) tests the same question in a usable form.
- **K0, KM (Claude Code) and recency a/b** are not run on either machine. On the second machine the Claude Code gate failed
  twice: each time a model call was still in flight when a trial hit its 90-minute agent limit (start + duration of each
  close lands 12 to 40 s after the agent's timeout). That is the model's speed against Claude Code's limits, so a gate here
  would fail the same way. The second machine is released for a separate exploratory project.

**Order now:** [none-shown, running]; then the all-shown rerun (item 1); then **evidence**, **generator**. Then the job is
released. Nothing else changes: designs, checks, comparators, and the primary test (done) are unaffected.

## Amendment B6 (2026-11-11, during the generator arm, before any blend trial)

**Change (user decision, "go"):** one new exploratory arm, **blend**, runs after the generator arm. The Claude Code and recency
arms stay not run (B5; D141).

**What it tests.** Every delivery arm so far gave the agent run 1's memory as a separate thing to read: read-first, none shown,
all shown, scoped and the index all left the scores where they were (D132, D139). Blend puts the same memory inside the task
description itself, as ordinary task text, and gives the agent no separate memory. The question is whether placement of this kind
makes a large difference where separate delivery did not. A second-machine test on one task (DAPT, Codex, 3 attempts, hidden
tests passed 52% without memory, 74% with it, 76% blended) was too small to say.

**The rewrite.** The same local model (qwen3.8:27b-mtp-q4_K_M, temperature 0.2) rewrites each of the 15 task descriptions once.
It sees only the original description and run 1's memory (`official/fm_local/blend_logic.py`, prompt hash recorded), never tests,
solutions or other tasks. One sample per task, seed 1; if the contract fails, one automatic redraw with seed 2, and no other
redraw. Contract: every backticked item, path, file name, snake_case or CamelCase name, flag and number of the original appears
verbatim in the rewrite; the rewrite does not talk about notes, memory, earlier runs, lessons or skills unless the original does;
it is not shorter than the original; it does not start with a preface. Nobody reads the rewrites before the trials (user
decision: a quick test). The rewrites stay in the guest, because they embed text from the gated memory; the repository gets
counts, sizes and hashes (`results/official/blend-report.json`).

**Failures.** A task whose rewrite fails the contract twice runs its original description and is left out of the blend
comparison (listed in the report). If fewer than 10 of 15 tasks have a valid rewrite, the trials are not run and this is
reported. The first (end-to-end) step is the rewrite of all 15 tasks plus one Word2Vec attempt; the counted set then reuses that
exact sample, with no second draw.

**The arm.** Hermes (`LocalHermes`) with no memory, 45 trials (15 tasks x 3), the rewritten description as the task text. Every
other setting is the control's. `blend_check.py` verifies on every trial that the model's first message is the expected text.
The set's serving, arm and trial checks run as for every arm.

**Comparisons (exploratory, labelled so).** Blend vs no memory (A0) and vs HM run 1 (same memory, usual delivery), over tasks
with a valid rewrite: strict pass rate (primary) with the preregistered study's paired sign-flip, and hidden tests passed.
**Written before any trial: a clear effect means hidden tests passed up by at least 0.15 per task over HM run 1 with one-sided
p < 0.05, or strict pass rate up on at least 3 tasks and down on none against HM run 1.** Anything less is reported as no clear
effect. Not part of the FORGE submission.

**Time.** About 1 hour for the rewrite and 15 to 17 hours for the set. The driver (`official/vm/next-study-6.sh`) refuses to
start after Nov 16 06:00.

**Unchanged:** every other arm, the primary test (done), the plan's checks. Mechanism: `official/vm/derive_blend.py` and
`run-blend.sh` (new files; `derive_arm.py` and the running drivers are not edited), `blend_hermes.py`, `blend_rewrite.py`,
`blend_check.py`, tests in `official/tests/test_blend*.py`. A guard (`official/vm/handover-b6.sh`) stops `next-study-5.sh` right
after the generator arm's last check, before it releases the job, and queues `next-study-6.sh`.

## Amendment B7 (2026-12-08, before any search, searchnotes or control2 trial)

**Change (user decision, Dec 8: "do it in a sound way ... like prev only six tasks").** Three new exploratory arms, each
15 tasks x 3 attempts = 45 trials under every rule in "What stays exactly as in the main study". They test the claim of
"The bitter lesson for agent memory" (Arjun Kumar, hatchery.build, 2026-12-02): letting the agent search its own raw logs
with full-text search and SQL matches or beats memory systems that compress logs into notes, while notes ("wiki") help
weaker models.

**The arms.**

| Arm | Memory | Added | Hatchery equivalent |
|---|---|---|---|
| search | none | the four search tools over the whole corpus, and the search prompt | raw logs |
| searchnotes | HM run 1's memory, loaded as in HM | the same tools and prompt | raw logs + wiki |
| control2 | none | nothing: the no-memory control (A0) again | stateless |

control2 runs between the other two, so the three sets share one time window. It exists because the slice (Dec 6-7) did
worse on word2vec than the main study did with similar notes; if control2 differs clearly from A0 (the rule below), the
search arms are compared only with control2, and main-study arms are reported as not comparable.

**The tools** (`official/fm_local/sessions_plugin/`): `sessions_list`, `sessions_search`, `sessions_read` and
`sessions_query`, a Python port of `lib/sessions.ts` in github.com/clavia-labs/agent-memory-benchmarks (pushed
2026-12-03): the same tables, FTS5 `porter unicode61` tokenizer, bm25 ranking, snippet call, policy limits (50 listed,
25 hits, 60 turns, 100 rows, 32,768 characters, 8,192-character queries, 32-token snippets), read-only SELECT/WITH rule and
tool descriptions. Departures, all disclosed:
- `sessions_read` takes the turns from the index's `turns` table, not one SQLite file per session (same rows).
- The pinned Hermes hides plugin tools behind its tool_search bridge. The plugin adds its four names to Hermes's core-tool
  list so the model sees them directly, as Hatchery's agent does. Checked on the pinned source with the study's real config:
  the visible tool list is the control's plus exactly these four.
- Tool parameters use plain JSON types instead of nullable unions, for the local model server.

**The index** (`official/fm_local/build_sessions_index.py`): one session per corpus v1.1 record (750), in file-name order,
turns from `followup/learn-plus/render_corpus.load` (all five formats, full text, nothing cut): 69,722 turns, 146.7 M
characters, sha256 `2de043a4…`. Corpus records carry no reliable order, so `date` is the record's first ISO date (16 have
none) and means little.

**The prompt** (through `agent.system_prompt`, as read-first and all-shown): Hatchery's CL-bench first-turn status line and
its two instructions about the session tools, with "episodes" changed to "sessions" and "schemas," dropped; its other lines
(the CL-bench JSON answer format) do not apply. Text in `official/fm_local/arm_logic.py` (`SEARCH_PROMPT`). This prompt
asks the agent to search first, so it is also a nudge; read-first (HM1 plus a nudge) is the reference for that part.

**Checks.** Each arm first runs one uncounted end-to-end Word2Vec trial. `arm_check.py` checks every trial: the prompt the
model received, the index digest and session count, and the plugin's own record that it registered the tools, made them
direct, found the index and has FTS5; memory shown in searchnotes and not in search or control2. The serving and trial
checks and the no-reward rerun rule (B3, B5) apply unchanged.

**Comparisons (exploratory, labelled so).** Statistics as in B6: strict pass rate (primary) with the paired sign-flip over
the 15 tasks, and hidden tests passed. **Written before any trial: a clear effect means hidden tests passed up (or down) by
at least 0.15 per task with one-sided p < 0.05, or strict pass rate up (or down) on at least 3 tasks and in the other
direction on none.** Anything less is reported as no clear effect.
1. search vs control2: does searching the raw logs help? (one-sided, search > control2)
2. searchnotes vs HM1: do the tools add anything to the notes? (one-sided, searchnotes > HM1)
3. search vs HM1 and searchnotes vs search: Hatchery's two comparisons, logs vs notes and the wiki delta (two-sided,
   descriptive).
4. control2 vs A0: drift check (two-sided, rule above).
Also reported: tool calls per trial by tool, and the share of trials that searched at all.

**Order and time.** search, control2, searchnotes, each with its end-to-end trial first, in one held job after StaleStream's
job 335341 (agreed with the StaleStream advisor session, Dec 8). About 60 h. Not part of any submission.

## Amendment B8 (2026-12-09 10:00, during the search set, before its result)

**What happened.** The local model server stopped serving at 22:54:15 on Dec 8 (Pacific; the last completed call). Every
later call waited its full 15 minutes and was cut, with the model idle, until I found the stall at 09:50 on Dec 9. I stopped
the Ollama process tree and started an identical server (same image, binds, environment and port 47619) in a detached GPU
step of the same job, as in D122; the relay, VM and running set were untouched. The first call after the restart was served
at 09:54:37. The cause is not known. The overnight check-in that should have caught it had died with its session.

**Rule, the B3 rule again, fixed before the search set's result.**
- Every search trial whose agent ran at any time in the window 2026-12-08 22:54:15 to 2026-12-09 09:54:40 (Pacific,
  `official/vm/serving-incidents-b8.json`) is an infrastructure casualty. It is set aside (kept, in
  `fm-tasks-arm-search.incident-b8/`) and rerun, **whatever its result**, through the same resume path as the official
  no-reward rerun. At the time of writing that is 10 trials, every one ended AgentTimeoutError and none passed.
- Serving faults inside that window, and only those, are excused (`check-serving.py --incidents`). The rerun itself must
  pass the normal serving, arm and trial checks with nothing excused.
- The search set's own end-of-set check stays strict, so the driver stops there as designed. A recovery job
  (`official/vm/run-recover-b8.sbatch` running `official/vm/next-recover-b8.sh`, queued behind the running job so the GPUs
  are not released) applies this rule, then continues with control2 and searchnotes through `next-study-7.sh`. Any other
  stop reason: it does nothing.

**B8 addendum (2026-12-09 11:00, same set, before its result).** The replacement server ran as a step launched from my
shell; that step was killed at 10:43:25 when the shell was cleaned up, and calls were refused until an identical server,
now launched from a tmux session so it outlives the shell, served its first call at 10:48:32. A second window,
10:40:28 (last completed call) to 10:48:32, is added to `serving-incidents-b8.json` under the same rule: every search
trial whose agent ran in it is set aside and rerun whatever its result, and only faults inside it are excused.

**B8 addendum 2 (2026-12-10, after the search set ended; written before any B7 comparison).** The recovery job (336465)
held on 2026-12-09 20:05 because one relay record stayed a fault with both windows left out: a client close at 22:54:13 on
Dec 8. It is the stall's first call. Its body (sha 106889c2caa6) started at 22:54:13, Ollama logged it "200" at 22:54:15
with no usable output, the client closed it after 1.6 s, and the same body was then retried at 22:54:28, 22:54:46 and
23:09:51, each waiting into the 15-minute stall. The window had been opened at Ollama's last "200" line, which was this
call, so it began 2 s late. The window now starts at 22:54:13. This only reclassifies that one record: the trials set aside
are the same 11 either way (checked against the summary), all chosen by when their agents ran, not by result, and the
record's trial (awilix-release-tier-explicit, vc8z2dd) was already among them.

Separately, the grader key had stopped working (HTTP 401 on 2026-12-09 20:50), so all 9 APEX search trials have
`judge=error` and a 0 reward that was never graded; every earlier set had 9 of 9 judges completed. The set check did not
look at judge status. Both trial checks (`next-study-7.sh`, `next-recover-b8.sh`) now fail any set with a judge that did
not complete. The 8 APEX search trials outside the windows are regraded with a working key, verifier only, by
`harbor trials regrade` as in D81 (agents are not rerun); the ninth (DRc92Gd) is rerun under B8. No APEX search result is
counted until its judge has completed.
The regrade is `official/vm/regrade-b8.sbatch` (CPU only). It regrades exactly the 8 trials, stops at the first judge that
does not complete, and writes `official/vm/REGRADE_B8_OK` only when the rebuilt summary shows 8 completed judges and the one
set-aside error. The recovery driver now also accepts its own Dec 9 hold as the expected stop, holds unless
`REGRADE_B8_OK` exists, and holds if a 1-token request with the grader key does not return 200 before any trial runs.

Recovery job 337676 (Dec 10, 23:01–23:02) passed the serving re-check, the regrade check and the key probe, and listed the
same 11 window trials. It then set none of them aside, because `lib.sh` overwrote the driver's trial-list variable. The resume
found no trial missing, ran nothing, and rebuilt the summary and audit from the unchanged trials, so the scores stay the same.
It then held on the rerun serving check: that check read Ollama logs the set had not created yet. The driver now uses its own
variable name and fails unless all listed trials were moved. It starts the rerun's serving check at line 0 when the set opens a
new log. It accepts its own "rerun serving check failed" hold only while all 11 window trials are still in place. Nothing about
which trials are set aside or how they are checked has changed.

**B8 addendum 3 (2026-12-11, after the rerun of the 11; written before any B7 comparison).** Recovery job 337945 set the 11
trials aside (all 11 moved; the count was checked) and reran them from 00:00 to 04:44 on Dec 11. Its arm check passed: 45
trials, 0 exceptions, 9 of 9 APEX judges completed. It held on its own serving check: 1 of 4 client closes did not fall at an
agent's end. Its fresh Ollama took 70.98 s to load the model; the 335495 load had taken 12.40 s. The first rerun trial
(apex-brightpath-market-share__m3gDVdQ, agent 00:03:39 to 00:27:28) opened with two concurrent calls that queued behind that
load. One was a 358-token side call (body f9e8e066e842). Its size fits Hermes's auxiliary title call, but the body is not
kept, so that is not confirmed. The client closed it at 40 s with no answer (Ollama later wrote it to a broken pipe). The
main call (e06654fa7a57) waited 85 s and was answered 200. No other fault appears: 0 client aborts, 0 HTTP 5xx, 0 upstream
errors, and the other 3 closes are D99 agent-end cuts. No new excuse rule is added. The one call becomes a third incident
window in `official/vm/serving-incidents-b8.json` (b8-rerun-cold-start, 00:04:01 to 00:04:41 Dec 11). The trial whose agent
ran during it (m3gDVdQ only) is set aside in fm-tasks-arm-search.incident-b8-cold/ whatever its result (it scored 0) and
rerun the same way, with the rerun's own serving check and no window excused. With the window, the 337945 log checks clean
(3 of 3 closes at an agent's end). Logs: ~/fm-extract-20261116/search-arm/serving-337945/.

The driver's round 2 skips the Dec 8-9 serving re-check. That check passed in both 337676 and 337945, and it can no longer pass
as written: its D99 excuses read the agent end times in the current summaries, and the 11 trials it excused have since been
replaced. Round 2 accepts only the case where m3gDVdQ is the sole window trial. If that rerun's serving check fails again, the
driver holds for the owner and goes no further.

**B8 addendum 4 (2026-12-11, while control2 is running; written before any B7 comparison).** At about 15:02 PST on Dec 11
the grader key reached the API usage limit set on its workspace. Every judge call then returned 400 ("You have reached your
specified API usage limits"). Control2 APEX trials graded before that completed normally (ZE5sFgm, 9qpsBgQ, 4K3vZrv). DGNiUjY
ended with judge=error, and qpsXtG7 was being graded when this was found. The owner raised the limit at about 16:30, and a
1-token probe then returned 200. Agents and the other benchmarks (graded inside the VM) are unaffected. The response repeats
addendum 2. `official/vm/regrade-c2.sbatch` (a copy of regrade-b8.sbatch) runs after the control2 job ends. It runs only if
control2 stopped on its trial check, with judge errors as the only failure and a passing serving check. It regrades, verifier
only, every control2 trial whose judge did not complete. It keeps the originals in fm-tasks-arm-control2.judge-error/ and never
regrades a merged completed grade. It writes `official/vm/REGRADE_C2_OK` when all 45 rows read judge completed (9 APEX). Then
next-study-7.sh resumes. A gap found while writing this: a set that had already finished counted as complete without its
trial check, so a finished set with judge errors would have been passed over on resume. Such a set now must pass the trial
check (judges included) before it is skipped.
