# Hermes /learn on FrontierMemory: how much of the corpus the writer reads, and a change that makes it read more

FrontierMemory is a benchmark for agent memory. In its Hermes setup, a writer model runs Hermes's `/learn` command over a corpus of 750 earlier agent attempts at the benchmark's tasks (corpus v1.1) and writes notes as Hermes skills. A task agent then gets those notes when it takes the tasks. Our earlier failure analysis traced 19 failed requirements back to the corpus. The tasks don't state them, but the corpus does, mostly in later turns where the person who set the task answers questions or asks for changes, or where the verifier gives feedback. In our main experiment's /learn runs 1, 3 and 4 (October to November 2026), the writer never read the passages for 7, 14 and 7 of the 19.

We changed how the corpus reaches the writer and ran 3 sessions each of the official writer (A) and the changed writer (B) on the same hardware. Blind labellers then scored each set of notes against the 19 requirements. On a 0 to 5 scale, B's notes covered 2.98 on average and A's covered 0.71. In a six-task trial slice, B's notes did not change whole-task passes (0 of 18 for both), because the agent rarely opened the note that held the rule. With every note shown in the prompt, the agent acted on B's notes and passed word2vec twice. `DOWNSTREAM.md` has the trial results and the run check of the Hermes delegation patch.

This folder has the evidence and four upstream patches: two for NousResearch/hermes-agent and two for letta-ai/frontiermemory. No corpus text, generated notes or trajectories are included; the corpus is gated.

## Setup

- Writer: Hermes at d923a5eb, model `qwen3.8:27b-mtp-q4_K_M` served by Ollama with a 262,144-token context and one request at a time, reasoning effort `max`.
- Hardware: 2× RTX 3090 on one BCC node, the same hardware as our main experiment's writer. BCC is UC Riverside's Slurm cluster. Sessions ran one after another in the order A-1, B-1, A-2, B-2, A-3, B-3.
- Limits: 6 hours per session. B also had a 5 h 50 min deadline that exports whatever has been written so far. No session reached either.
- Container: Ubuntu 24.04 with the packages from the FrontierMemory Docker image for the Hermes writer. The corpus was mounted read-only.

`evidence/sessions.json` records each session's Slurm job, GPUs, driver checksums, start and end times, tool calls and token use.

## Bugs in the /learn workflow

1. The writer reads the first message and little else. In the ATIF records, the maintainer's answers, follow-up requests and verifier feedback are later user steps. (ATIF is the trajectory format most records use.) The writer wrote its own parsing scripts. These took the first user message, broke on two of the five container formats, and cut records to 150 to 500 characters. In this replication the A writers called `read_file` 1 to 3 times per session and did nearly everything else through `execute_code`.
2. Delegation can stall against a local model. Hermes runs up to 10 subagents at once. Against one Ollama slot, they queue until Hermes's first-byte timeouts (900 s here) fire. In our main experiment, writer run 2 started 7 subagents, hit 127 first-byte timeouts over 254 calls and ran out its 6 hours. A separate generator configuration made 3 delegate calls, hit 24 timeouts and also ran out of time. The stall does not happen every time: session A-2 here delegated 5 tasks in one call, all 5 finished, and the session ended in 2 h 9 min.
3. A session that times out leaves nothing. The driver writes `hermes-result.json`, the trajectory and the skills only after the turn returns. Run 2's Hermes home has logs and no skills.
4. MEMORY.md is used up on links. The task agent gets MEMORY.md in every system prompt, but the driver fills it with a bare list of skill links. The skill index that Hermes shows the agent cuts descriptions to 60 characters. The agent is told to load a skill only when it lacks the knowledge. In the earlier failure analysis, notes went unopened on 6 tasks. Requirements that the notes covered were met 0.83 of the time with the plain index and 1.00 when the agent was nudged to open the notes or had them pasted in.
5. Endpoints are hard-coded. `provider_route` fixes the OpenAI and Anthropic URLs, so running a local model means patching the driver.

## What condition B changes

- `render_corpus.py` turns each record into Markdown before the session. Each file has every human turn in full (the request, follow-ups, answers to the agent's questions, verifier feedback and the verdict), then the agent's final message and a capped timeline. It reads all five formats and groups records by task family in `INDEX.md`.
- `hermes_learn_plus.py` asks the writer for four things:
  - cover every family with two or more records, and every record that has follow-ups or feedback
  - weight passing runs over failing ones
  - write one skill per family, with a description that names the task
  - keep a coverage ledger

  One follow-up turn lists any families the ledger misses. Delegation is off. MEMORY.md routes the task agent to each skill and fits the 2,200-character memory budget.
- `run_original.py` runs the official driver unchanged, apart from the local base URL and a log of each tool round. Both conditions use that log.

B changes the input, the prompt and MEMORY.md together. These results don't say how much each change contributes.

## Results

| Session | Minutes | Skills | Tool rounds | `read_file` calls | Notes coverage (G_c) | Exposure (E_c) |
|---|---|---|---|---|---|---|
| A-1 | 34 | 1 | 78 | 2 | 0.50 | 0.83 |
| A-2 | 129 | 1 | 120 | 3 | 1.64 | 1.83 |
| A-3 | 23 | 1 | 51 | 1 | 0.00 | 0.00 |
| B-1 | 90 | 9 | 100 | 15 | 2.26 | 4.33 |
| B-2 | 124 | 21 | 109 | 37 | 3.60 | 4.33 |
| B-3 | 87 | 9 | 122 | 10 | 3.10 | 4.33 |

A-2 logged 120 tool rounds over 31 parent API calls; the round log appears to include its subagents' rounds. All six sessions exited normally. Each A session wrote one general playbook. B wrote 9 to 21 skills, grouped by task family, and its MEMORY.md came to 2,188 to 2,196 characters.

### Notes coverage (G_c, 0 to 5)

`score_notes.py` removes method words from each notes folder (file names like INDEX.md, record IDs, format names) and gives it an anonymous ID. A separate model labeller, which sees only one packet and a private brief, marks each requirement yes, partial or no and quotes the supporting text. Every cited quote was checked and appears verbatim in its packet. The 19 requirements come from 7 tasks. 17 of them fall into five task clusters (awilix, w2v, cookie, delivery, dapt); labels score yes 1, partial 0.5, no 0, are averaged within each cluster, and the five cluster means are summed. The other two, cattrs:R6 and dapt:R9, are labelled and reported but not counted. A mean 0.71, B mean 2.98, difference 2.27. The bootstrap 95% interval is 1.28 to 3.26. The exact one-sided permutation p is 0.05, the smallest p possible with 3 sessions per condition. Per-requirement labels are in `evidence/notes-coverage.json`.

The labelling method was checked before this run. Labellers given the notes from our main experiment's runs 1, 3 and 4 agreed with the earlier blind labels on 49 of 57 requirement labels. All 8 disagreements were on the DAPT network-statistics requirements (dapt:R7 to R10) or cookie:R5. That check is from the earlier failure analysis; its labels are not in this folder.

### Exposure (E_c, 0 to 5)

`exposure.py` checks which key passages for each requirement (short quotes from the corpus, checked by hand to state the requirement) appear in the tool results the writer received. A averaged 0.89 and B 4.33. cattrs:R6 has no key passage, so 18 requirements can be checked. Each B session reached 16 of them. No session reached w2v:R2 or w2v:R3. The rendered corpus does hold a key passage for both, in a user turn of record t0212 and in record t0643, so the B writers did not read those records closely enough. Two further passages sit inside an agent command that the renderer cuts at 400 characters. Raising the cap to 2,000 would add those 2 of 47 passages and grow the rendered corpus by 19%, without covering any new requirement, so the cap stays. `evidence/exposure.json` has the per-requirement table.

### Misleading notes

Labellers flag a passage that would push the agent toward breaking a requirement. There were 7 such flags across the B notes and 1 across the A notes (`evidence/misleading-flags.json`). Five of the B flags are on the two awilix requirements and appear in all three B sessions. For B-3, the labeller said the notes leave version bumps to the maintainer, which can stop the agent from making the bump the check requires. The other two flags are on cookie:R5 and dapt:R9.

## Limits

- Notes that state a requirement do not guarantee that an agent meets it. A trial slice would test that: about 6 tasks × 3 attempts, once with A notes and once with B notes. It has not run because it is waiting for GPU time.
- There are only three sessions per condition, so p = 0.05 is as low as the permutation test can go. Every B session scored above every A session.
- The labelling is not fully blind. B packets are longer (68k to 185k characters against 34k to 42k), so length hints at the method. The labellers are also models, not people.
- B sessions took 87 to 124 minutes. Two of the three A sessions finished in under 35 minutes, and the third took 129.
- The Hermes learn-guidance patch has not been measured on its own. B's prompt follows the same rules, but B also changes the input.

## Upstream patches

The patches are in `evidence/patches/` and apply with `git am`. They are built on hermes-agent `61898f28` and frontiermemory `6508416`, the fork mains on 2026-12-06. The audit itself ran Hermes `d923a5eb` and FrontierMemory `9af28c2f`. They are authored under the owner's GitHub noreply address. Upstream-ready PR and issue texts, following each repo's template, are in `upstream/`. `pr-descriptions/` holds the bodies of our two fork PRs and the earlier per-PR Hermes drafts.

Open on our forks:

- Hermes fixes: https://github.com/Vedant2100/hermes-agent/pull/1
- FrontierMemory: the modified writer as an opt-in coverage mode, plus the driver fixes: https://github.com/Vedant2100/frontiermemory/pull/1
- Hermes skill loading in one-shot sessions: https://github.com/Vedant2100/hermes-agent/issues/2
- Benchmark defects: [DAPT port-scan verdict](https://github.com/Vedant2100/frontiermemory/issues/2), [Eurogrid reference rounding](https://github.com/Vedant2100/frontiermemory/issues/3)

| Repo | Patch | Bug | Tests |
|---|---|---|---|
| NousResearch/hermes-agent | `delegation-local-endpoints-serial`: a batch whose routes are all local endpoints runs one child at a time unless `delegation.max_concurrent_children` is set | 2 | 5 new; 251 delegation and subagent tests pass in Hermes's own test environment; `scripts/check` passes |
| NousResearch/hermes-agent | `learn-transcript-guidance`: `/learn` guidance for agent transcripts (read every human turn, check each file's schema, weight by outcome, cover every task group, keep a coverage ledger) | 1 | 1 new; 26 `/learn` tests pass; `scripts/check` passes |
| letta-ai/frontiermemory | `driver-round-log-deadline-base-url`: log each tool round as it finishes, optional deadline with partial export, `FM_HERMES_BASE_URL` | 3, 5 | new `tests/test_hermes_dream.py`; full suite 128 pass |
| letta-ai/frontiermemory | `driver-memory-routing`: with the opt-in `--memory-routing` flag, MEMORY.md lists routing entries within the 2,200-character budget for any number of skills; off by default | 4 | budget tests for 1 to 400 skills; full suite 135 pass |
| letta-ai/frontiermemory | `driver-coverage-mode`: condition B itself as an opt-in `--coverage` mode in the driver (corpus rendering, coverage request and ledger, one follow-up turn, delegation off, routing on); default unchanged; one real end-to-end session passed and exposed the index-size bug, now fixed | 1, 2, 4 | new `tests/test_hermes_coverage.py`; full suite 141 pass |

Open hermes-agent PR #110946 already deals with skill description length, so these patches leave it alone.

## Files

- `evidence/sessions.json`: per-session run metadata.
- `evidence/notes-coverage.json`: G_c per session and per cluster, labels, condition means, permutation p and bootstrap interval.
- `evidence/exposure.json`: E_c, which requirements each session's writer was shown, and tool call counts.
- `evidence/misleading-flags.json`: which requirements each session's notes were flagged on.
- `evidence/notes-coverage-v2.json`, `evidence/exposure-v2.json`: the relabelling with a new seed, A, B and C-1.
- `evidence/slice-results.json`: per-trial results of the trial slice (A, B, B with every note shown).
- `evidence/c1-delegation.json`: the C-1 writer's helper subagents, their status and run times.
- `DOWNSTREAM.md`: the trial slice, the trial-record analysis, C-1, and the comparison with Letta's post.
- `evidence/patches/`: the four upstream patches.
- `upstream/`: PR texts for hermes-agent (2) and frontiermemory (3, including the coverage mode), the Hermes one-shot skills issue, and the two benchmark issues, ready to file.
- `pr-descriptions/`: the bodies of our fork PRs (`hermes-agent-fork-pr-1.md`, `frontiermemory-hermes-driver.md`) and the earlier per-PR Hermes drafts.
- Code: `../render_corpus.py`, `../hermes_learn_plus.py`, `../run_original.py`, `../score_notes.py`, `../exposure.py`, `../bcc/writer-session.sbatch`.

To rerun a session you need corpus access. Set `COND` (A or B), `ID` (session name) and `CODE` (a read-only copy of the driver files) and submit `bcc/writer-session.sbatch`.
