# learn-plus: a /learn writer that reads the whole FrontierMemory corpus

Hermes `/learn`, as the FrontierMemory driver runs it, writes skills from the 750-record v1.1 corpus. The v3 failure analysis traced 19 failed requirements that the tasks themselves do not state back to the corpus. Most of them are in the corpus, and the writer never read them: 7 of the 19 in run 1, 14 in run 3 and 7 in run 4. This folder holds a modified writer (condition B), a runner for the official writer with logging added (condition A), the scorers that compare them, and drafts of the upstream fixes.

No corpus text, generated notes or trajectories are committed here. They stay in the private extract.

## Bugs found in the /learn workflow

1. **The writer reads the first message and little else.** In the ATIF records the maintainer's answers, follow-ups and verifier feedback are later user steps. The writer's own parsing scripts took the first user message, broke on two of the five container formats, and sampled or cut records to 150 to 500 characters. Lessons from failing runs were also kept as rules.
2. **Delegation stalls on a local model.** Hermes defaults to 10 concurrent subagents. Against one Ollama slot they queue until their first-byte watchdogs fire. Run 2 started 7 subagents, hit 127 first-byte timeouts over 254 calls and ran into the 6-hour limit; the generator arm made 3 delegate calls, hit 24 timeouts and also ran out the clock. Runs 1, 3 and 4 never delegated and finished in about 20 to 24 minutes.
3. **A timed-out session leaves nothing.** The driver writes `hermes-result.json`, the trajectory and the skills only after the turn returns. Run 2's Hermes home has logs and no skills.
4. **MEMORY.md is spent on links.** The task agent loads MEMORY.md into every system prompt, but the driver writes a bare list of skill links there. The skill index cuts descriptions to 60 characters, and the agent is told to load a skill only when it lacks the knowledge. Notes went unopened on 6 tasks; requirements the notes covered were met 0.83 of the time with the plain index and 1.00 when the agent was nudged to open them or had them pasted in.
5. **Endpoints are hard-coded.** `provider_route` fixes the OpenAI and Anthropic URLs, so a local model needs a patch to the driver.

## Changes in condition B

- `render_corpus.py` renders each record to Markdown before the session: every human turn in full (request, follow-ups, answers to the agent's questions, verifier feedback, verdict), then the agent's final message and a capped timeline. It handles all five formats and groups records by task family into `INDEX.md`.
- `hermes_learn_plus.py` asks the writer to cover every family with two or more records and every record with follow-ups or feedback, to weight passing runs over failing ones, to write one skill per family with a description that names the task, and to keep a coverage ledger. One follow-up turn lists the families the ledger misses. Delegation is off. A deadline interrupts the session before the harness limit and exports the skills written so far, and MEMORY.md routes the task agent to each skill.
- `run_original.py` runs the official driver unchanged except for the local base URL and a per-round log, which both conditions share.

## Measurement

- **Notes coverage (G_c, 0 to 5).** `score_notes.py` scrubs each notes folder of method words, anonymises it, and an outcome-blind labeller marks each of the 19 requirements yes, partial or no against a private brief. Requirements are averaged within five task clusters. As a check, labellers given the historical notes of runs 1, 3 and 4 agreed with the v3 blind labels on 49 of 57 requirement labels; all 8 disagreements are on the DAPT network-statistics requirements or the stray-file requirement.
- **Writer exposure (E_c, 0 to 5).** `exposure.py` checks whether verified key passages for each requirement appear in the tool results the writer received.
- **Trial slice.** The six tasks behind the requirements, run by the official Hermes task agent once with each notes set (3 sets per condition, so 18 trials per condition), on the BCC VM. Results below and in `pr/DOWNSTREAM.md`.

Writer sessions ran on BCC (`bcc/writer-session.sbatch`), one at a time on 2×RTX 3090, the hardware the study's writer used: 3 of A and 3 of B, interleaved A-1, B-1, A-2, B-2, A-3, B-3. The Colab scripts in `colab/` are unused because G4 allocation returned HTTP 503 on all 15 attempts.

## Upstream drafts

Patch files are kept in the private extract until the owner opens the PRs.

- NousResearch/hermes-agent: a delegation batch whose routes are all local endpoints runs one child at a time unless `delegation.max_concurrent_children` is set (bug 2). `/learn` guidance for agent transcripts: read every human turn, check each file's schema, weight by outcome, cover every task group (bug 1). Open PR #110946 already handles description length.
- letta-ai/frontiermemory: the driver logs each tool round as it completes, takes an optional deadline with partial export, and accepts `FM_HERMES_BASE_URL` (bugs 3 and 5). A separate, opt-in change writes MEMORY.md as routing entries within the 2,200-character memory budget (bug 4). A third change puts condition B itself into the driver as an opt-in `--coverage` mode.

## Results (2026-12-06)

All six sessions exited normally; none hit the deadline. A ran 23 to 129 minutes, B 87 to 124.

| Session | Minutes | Skills | Tool rounds | read_file calls | G_c | E_c |
|---|---|---|---|---|---|---|
| A-1 | 34 | 1 | 78 | 2 | 0.50 | 0.83 |
| A-2 | 129 | 1 | 120 | 3 | 1.64 | 1.83 |
| A-3 | 23 | 1 | 51 | 1 | 0.00 | 0.00 |
| B-1 | 90 | 9 | 100 | 15 | 2.26 | 4.33 |
| B-2 | 124 | 21 | 109 | 37 | 3.60 | 4.33 |
| B-3 | 87 | 9 | 122 | 10 | 3.10 | 4.33 |

Each A session wrote one general playbook; B wrote one skill per task family.

- **Notes coverage:** G_c is 0.71 for A and 2.98 for B (out of 5). B minus A is 2.27, with a bootstrap 95% interval of 1.28 to 3.26. The exact one-sided permutation p is 0.05, the smallest value possible with 3 sessions per condition.
- **Exposure:** E_c is 0.89 for A and 4.33 for B. Every B session reached 16 of the 18 requirements that have key passages; no session reached w2v:R2 or w2v:R3. The rendered corpus holds a key passage for both, so the B writers did not read those records closely enough (see `pr/WRITEUP.md`).
- **Misleading notes:** labellers marked 7 labels as misleading across the three B sessions and 1 across the three A sessions. Five of the B marks are on the two awilix requirements, in all three sessions. For B-3 the labeller's reason was that the notes leave version bumps to the maintainer, which can stop the agent from making the bump the check requires. The other two are cookie:R5 and dapt:R9.
- **Blindness:** labellers saw anonymised, scrubbed packets. B packets are longer (68k to 185k characters against 34k to 42k for A), so packet size is a cue to the method.

Coverage of a requirement in the notes is not the same as the agent meeting it. The trial slice below tests that.

## Trial slice (2026-12-06 to 2026-12-08)

Six tasks, one attempt with each of the 3 notes sets per condition (18 trials per condition). Full results and the trial-record analysis are in `pr/DOWNSTREAM.md`. A second, independent round of blind labels (new seed, also covering C-1) gave the same condition means; it moved B-2 to 3.35 and B-3 to 3.35 and found one more misleading mark in A. Both rounds are in `pr/evidence/`.

| Notes | Whole-task passes | dapt tests passed (of 14) |
|---|---|---|
| A | 0 / 18 | 4, 3, 5 |
| B | 0 / 18 | 12, 12, 12 |
| B, every note shown in the prompt | 2 / 18 (word2vec) | 11, 12, 12 |

In our main study, on the same six tasks, the official notes passed 1 to 2 of 18, all-shown official notes 2 of 18, and arms that made the agent read its notes reached 11 to 12 dapt tests. So B with every note shown ties the main study and does not beat it; `pr/DOWNSTREAM.md` has the full comparison. With normal loading the agent mostly did not open the note that held a rule, because each skill's "when to load" line quotes corpus prompt openings that the test tasks do not share. With every note in the prompt the agent followed the notes, including a wrongly inferred release-tier rule. The agent needs to find the right note, and the note needs to be right. Letta's post on dreaming and search (https://www.letta.com/blog/is-search-all-you-need/) credits the always-loaded index with cueing retrieval when frontier models write it. Hatchery's post (https://hatchery.build/blog/the-bitter-lesson-for-agent-memory) argues for skipping notes and letting the agent search the raw logs. `pr/DOWNSTREAM.md` compares both with our results and describes the queued test of Hatchery's setup on all 15 tasks (amendment B7).

Condition C (the official driver on Hermes with our two patches) finished one writer session. Its notes score G_c 1.43 and E_c 3.17. Its 5 helper subagents ran one at a time with no first-byte timeouts, which is what the Hermes delegation patch claims.

## Status (2026-12-08)

Writer comparison and trial slice done. Open: index lines written by kind of task, flagging inferred rules, a frontier-writer slice, and a full C rerun if the Hermes PR needs task-level evidence.
