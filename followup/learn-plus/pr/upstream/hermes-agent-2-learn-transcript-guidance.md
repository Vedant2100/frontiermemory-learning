Title: feat(learn): guidance for learning from agent transcripts
Branch: Vedant2100/hermes-agent feat/learn-from-agent-transcripts (built on 61898f28)

Suggested first step: open this as an issue, as the PR template asks for larger changes. The change is a prompt section, and we have not measured it on its own.

## What does this PR do?

It adds `_TRANSCRIPT_SOURCE_STANDARDS` to `build_learn_prompt`, after the knowledge-base standards. The section applies when the source is a set of agent transcripts, such as session logs, trajectory files, eval or CI runs, or exported chats. It tells the writer to:

- read every human turn in full, not only the first, and skim tool output
- check each file's schema before parsing it, since tools store the same field under different keys and answers to the agent's questions can sit inside tool results
- take conventions from runs that passed or were approved, and treat what a failing run did as a pitfall
- group transcripts by task, write one skill per kind of task with a description that names the task, and keep a ledger of the groups covered

## Why

We ran `/learn` with a local Qwen 27B writer on a corpus of 750 agent attempts in five log formats, from the FrontierMemory benchmark. For 18 of 19 requirements that later tasks failed, the corpus held at least part of the information, mostly in late turns where the person who set the task answered questions or asked for changes. The writer wrote its own parsers. These kept only the first user message, failed on two of the formats, and cut each record to 150 to 500 characters. Across three `/learn` runs, only 1 to 6 of the 19 reached the notes.

A writer whose prompt follows the same rules, given a pre-rendered corpus, scored 2.98 out of 5 on blind-labelled coverage of those requirements, averaged over 3 sessions. Stock `/learn` scored 0.71 over 3 sessions. The rendering changed as well as the prompt, so these numbers don't measure this section alone. One session of the stock FrontierMemory driver on Hermes with this section added scored 1.43; a single session is a data point, not a comparison.

## Related Issue

None found. #110946 deals with skill description length; this PR does not touch that.

## Type of Change

- [x] ✨ New feature (non-breaking change that adds functionality)

## Changes Made

- `agent/learn_prompt.py`: new `_TRANSCRIPT_SOURCE_STANDARDS` section, included in the built prompt.
- `tests/agent/test_learn_prompt.py`: `test_prompt_covers_agent_transcript_sources`.

## How to Test

1. `scripts/run_tests.sh tests/agent/test_learn_prompt.py tests/agent/test_learning_graph.py tests/agent/test_learning_graph_render.py tests/agent/test_learning_mutations.py`. On our machine this gives 26 passed.
2. Run `/learn` on a folder of agent transcripts and check that the prompt includes the "Agent transcripts as a source" section.

## Checklist

### Code

- [x] I've read the Contributing Guide
- [x] My commit messages follow Conventional Commits
- [x] I searched for existing PRs to make sure this isn't a duplicate
- [x] My PR contains only changes related to this feature
- [x] I've run `just test` on the tests for the code I changed (26 passed)
- [x] `just check` passes (24 checks ok)
- [x] I've added tests for my changes
- [x] I've tested on my platform: Linux (RHEL 8), Python 3.14.9

### Documentation & Housekeeping

- [x] Documentation: N/A. The prompt text is the change.
- [x] `cli-config.yaml.example`: N/A.
- [x] `CONTRIBUTING.md` / `AGENTS.md`: N/A.
