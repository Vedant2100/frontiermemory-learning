feat(learn): guidance for learning from agent transcripts

## What this changes

`build_learn_prompt` gets a new section, `_TRANSCRIPT_SOURCE_STANDARDS`, placed after the knowledge-base standards. It applies when the source is a set of agent transcripts: session logs, trajectory files, eval or CI runs, or exported chats. It tells the writer to:

- read every human turn in full, not only the first, and skim tool output
- check each file's schema before parsing it, because different tools store the same field under different keys, and answers to the agent's questions can sit inside tool results
- take conventions from runs that passed or were approved, and treat what a failing run did as a pitfall
- group transcripts by task, write one skill per kind of task with a description that names the task, and keep a ledger of the groups covered

## Why

In a transcript, the useful requirements are usually in the later turns: the person's follow-up answers, the reviewer's or verifier's feedback, and the final pass or fail. We ran `/learn` on the FrontierMemory corpus, 750 agent attempts in five log formats. The writer wrote its own parsers. These kept only the first user message, failed on two of the formats, and cut each record to 150 to 500 characters. It also kept lessons from failing runs as rules.

We did not measure this prompt section on its own. A writer whose prompt follows the same rules, given a pre-rendered corpus, scored 2.98 out of 5 on blind-labelled requirement coverage, averaged over 3 sessions. Stock `/learn` scored 0.71 over 3 sessions. That change included the rendering as well as the prompt, so the numbers don't measure this section alone.

## Tests

`test_prompt_covers_agent_transcript_sources` checks that the section is in the built prompt. The `/learn` prompt and learning-graph tests pass (26).

## Related

Open PR #110946 deals with the length of skill descriptions. This PR does not touch that.
