Local-endpoint delegation and /learn guidance for agent transcripts

Two changes from our FrontierMemory study, where Hermes `/learn` wrote skills from a corpus of 750 agent transcripts using a local Qwen 27B model on Ollama. Each commit can be reviewed on its own. Write-up and evidence: https://github.com/Vedant2100/frontiermemory-learning/tree/main/followup/learn-plus

## Background: what our FrontierMemory audit found

We ran FrontierMemory with 15 tasks × 10 conditions × 3 attempts. Hermes `/learn` wrote the notes from about 750 earlier agent trajectories, using a local Qwen 27B writer.

- **Little effect on task success.** No memory passed 6/45 tasks. The three generated-note sets passed 7, 4 and 8/45, which is +1 point on average (p = 0.50).
- **The tasks left information out.** 19 of the 57 distinct missed requirements needed information the task did not give. For 18 of those 19, the earlier trajectories held at least part of it.
- **The writer lost most of it.** Across three `/learn` generations, only 1 to 6 of the 19 were saved adequately. The writer never encountered the evidence for 7, 14 and 7 of them.
- **Most misses stopped at the writer.** There were 164 misses on requirements the task didn't give, in the arms that used generated notes. In 145 of them (88%), the writer missed or dropped the evidence: it never encountered it 110 times, and kept only part or dropped it 35 times. Only 18 stopped later, because the notes were not advertised or not opened.
- **Example.** A release-tier convention appears in 10 earlier conversations, always as a maintainer's follow-up late in the session. The writers read only the first user message (two runs), or the first and the last (one run). None of the three note sets had the convention, and 0 of 60 later attempts made the version bump.

The writer model writes its own parsers, so this is a failure of the pipeline we tested. It doesn't show a bug in a Hermes parser. Commit 2 targets that directly. Commit 1 comes from the same study: delegation stalled two of our writer sessions on a one-slot local server.

# 1. fix(delegation): run a batch on local endpoints one child at a time by default

### What this changes

A delegation batch runs up to `delegation.max_concurrent_children` children at once, and the default is 10. Many local setups serve one request at a time, for example Ollama with `OLLAMA_NUM_PARALLEL=1`, as in our runs. The extra children wait in the server's queue, their first-byte watchdogs fire, and they retry.

With this change, `spawn.py` picks the worker count per batch. If the user has not set `max_concurrent_children` and every runnable route's `base_url` is local according to `is_local_endpoint`, the batch runs one child at a time. Otherwise nothing changes. The batch size limit stays the same, and an explicit setting always wins.

### Why

We ran `/learn` against a local 27B model (Ollama, one slot, 900 s first-byte timeout). In one session the writer started 7 subagents, hit 127 first-byte timeouts over 254 API calls and ran out its 6-hour limit. In another it made 3 delegate calls, hit 24 timeouts and also ran out of time.

The stall depends on timing. In a later session the writer delegated 5 tasks in one call and all 5 finished. On a one-slot server, running children one at a time loses no throughput, because the server handles one request at a time anyway.

### Tests

`tests/agent/test_local_endpoint_delegation.py` adds 5 tests:
- all-local routes run one child at a time
- remote routes keep the default
- mixed local and remote routes keep the default
- an explicit setting wins on local routes
- a route with no base URL is not treated as local

The delegation and subagent tests pass with these included (251 tests).

### Not included

This doesn't detect a server that is local but configured for parallel requests. Users with one can set `delegation.max_concurrent_children`.

## Reproducing the stall

We saw the stall in our own `/learn` runs, which reviewers can't rerun without a gated corpus. We have not run the manual check below ourselves.

1. Start Ollama with `OLLAMA_NUM_PARALLEL=1` and any chat model, and point Hermes at it (`base_url: http://127.0.0.1:11434/v1`).
2. Give a task that delegates three subtasks, for example "Use delegate_task to have three subagents each summarise a different file in this repo."
3. Without the patch, the Ollama log shows three requests accepted together, with two waiting behind the first. With slow enough prefill, the waiting children hit their first-byte timeout and retry.
4. With the patch, the children's requests arrive one after another.
5. With `delegation.max_concurrent_children: 3` set, the patched build runs three at once again.

## Run check

We ran the official FrontierMemory `/learn` driver on Hermes d923a5eb with this branch's two commits applied, against a local Ollama server with one request slot (qwen3.8 27B). The writer split the corpus across 5 subagents with `delegate_task`. All 5 completed, and their run times (975 to 1,402 seconds) add up to the batch total (5,852 seconds), so they ran one at a time. No request hit a first-byte timeout. Without the patch, the same kind of run started the children together, and they failed on first-byte timeouts. The per-child numbers are in [c1-delegation.json](https://github.com/Vedant2100/frontiermemory-learning/blob/main/followup/learn-plus/pr/evidence/c1-delegation.json).

# 2. feat(learn): guidance for learning from agent transcripts

### What this changes

`build_learn_prompt` gets a new section, `_TRANSCRIPT_SOURCE_STANDARDS`, placed after the knowledge-base standards. It applies when the source is a set of agent transcripts: session logs, trajectory files, eval or CI runs, or exported chats. It tells the writer to:

- read every human turn in full, not only the first, and skim tool output
- check each file's schema before parsing it, because different tools store the same field under different keys, and answers to the agent's questions can sit inside tool results
- take conventions from runs that passed or were approved, and treat what a failing run did as a pitfall
- group transcripts by task, write one skill per kind of task with a description that names the task, and keep a ledger of the groups covered

### Why

In a transcript, the useful requirements are usually in the later turns: the person's follow-up answers, the reviewer's or verifier's feedback, and the final pass or fail. We ran `/learn` on the FrontierMemory corpus, 750 agent attempts in five log formats. The writer wrote its own parsers. These kept only the first user message, failed on two of the formats, and cut each record to 150 to 500 characters. It also kept lessons from failing runs as rules.

We did not measure this prompt section on its own. A writer whose prompt follows the same rules, given a pre-rendered corpus, scored 2.98 out of 5 on blind-labelled requirement coverage, averaged over 3 sessions. Stock `/learn` scored 0.71 over 3 sessions. That change included the rendering as well as the prompt, so the numbers don't measure this section alone.

### Tests

`test_prompt_covers_agent_transcript_sources` checks that the section is in the built prompt. The `/learn` prompt and learning-graph tests pass (26).

### Related

Open PR #110946 deals with the length of skill descriptions. This PR does not touch that.

The same session wrote notes that blind labellers scored 1.43 out of 5 for coverage of the corpus's task requirements, against 0.71 for the stock driver on unpatched Hermes (mean of 3 sessions). It is a single session, so treat it as a data point. In separate task trials, the agent seldom opened the right learned skill in one-shot mode; issue #2 describes the prompt that makes skill loading optional there. Details: [DOWNSTREAM.md](https://github.com/Vedant2100/frontiermemory-learning/blob/main/followup/learn-plus/pr/DOWNSTREAM.md).

# Tests and checks

Run in Hermes's own test environment, built with `python -m pm.build_env --group dev --group test` from the committed lock (Python 3.14.9, Linux):

- `scripts/run_tests.sh tests/agent/test_local_endpoint_delegation.py tests/agent/subagents`: 251 passed, 0 failed.
- `scripts/run_tests.sh` on the four `/learn` test files: 26 passed, 0 failed.
- `python scripts/check`: all 24 checks pass on each commit.

For upstream, the commits are also on two separate branches: `fix/local-endpoint-delegation-serial` and `feat/learn-from-agent-transcripts`.


