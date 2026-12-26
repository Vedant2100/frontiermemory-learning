<!-- Independent audit of PROPOSAL.md and results/COMPUTE-B7.md against the raw data, 2026-12-26. Its required edits were applied in the commit that adds this file. -->

## Audit of docs/blog/PROPOSAL.md and results/COMPUTE-B7.md (read-only, nothing edited)

The internal arithmetic holds: every count I could recompute from raw data matches. The main problems are framing. Several headline numbers are pooled across arms, depend on which labels you use, or are worded more strongly than their source. A few web claims are attributed wrongly or rest on a source we could not verify.

COMPUTE-B7.md was changed during my audit (commit 96134e9). I checked the new version. Its two rows that were in question are now supported:
- **Coverage writer:** delegation is off in `hermes_learn_plus.py` (`DISABLED_TOOLSETS` includes "delegation", present since its first commit d527fe1 on Dec 6). No `delegate_task` appears in the tool counts of B-1..B-6, so the usage figures cover the whole session.
- **Search index:** the sha256 of `index-v3/index.sqlite` is 2de043a4…, matching the row. `build_sessions_index.py` imports only sqlite and the corpus parser, with no model or network code. The original file timestamps (file created 14:23:29, last written 14:23:42) are consistent with a build of about 14 s. The old wording called 14:23:29 the time the folder was created; it is actually the folder's last-modified time. The new row replaces this.

### Claim table

| # | Claim in PROPOSAL.md | Source | Status | Note |
|---|---|---|---|---|
| 1 | 15 tasks, 10 kinds of memory, 3 tries, 450 attempts, 65 passed | summary-fm-tasks-{control,run1,run3,run4,arm-blend,arm-evidence,arm-placebo,arm-readfirst,exposure-all,exposure-none}.jsonl, recomputed | Correct; wording loose | 10×45 = 450. Passes 6+7+4+8+3+9+4+8+7+9 = 65. "10 kinds of memory" includes no memory, a placebo, and three runs of the same /learn method. Say "10 conditions". |
| 2 | 455 of 742 missed checks needed info inside the task | stages.json by_prompt_mode.blind (in_task_missed 455, total 742); v2 slide 3 | Numbers correct; headline overstated | Pooled over 10 arms, which the owner rule against pooled headlines forbids. It also depends on the labels: strict 357/742 (48%), auditors 407, explicit-only 51. v2 slide 27 itself says "the strict reading reverses the majority". Better: per arm, "20 to 27 of 45 failed trials in every arm missed only things the task gave", or per distinct requirement, 38 of 57. |
| 3 | 268 of those needed a search or a choice between sources | successes.json in_task_met_by_discoverability: search_or_choice 390 cells, 122 met, so 268 missed. 72+40+75+268 = 455 | Correct (blind labels, pooled) | Same pooling and label caveat as row 2. |
| 4 | "Most misses were not memory problems" | REPORT §4.7; v2 slide 8 "Available in the task does not mean memory-independent" | Overstated, and contradicts the post's own thesis | The post then argues that procedural memory should fix these misses. Say "most misses were in the task, not missing from it". |
| 5 | 287 other misses; the past runs held what most of them needed | 742−455 = 287; v2 slide 10: 16 full, 2 partial, 1 absent of 19 distinct | Correct per distinct requirement | |
| 6 | "The rest were lost before retrieval" | stages.json blind: 123 of 287 are in arms with no notes writer (control/placebo 70, evidence 25, blend 28); 18 of 164 stopped at advertisement or opening | Overstated | Only the 164 misses in notes arms have a writer stage at all. |
| 7 | Writer never saw the evidence: 110 of 164 misses in notes arms | stages.json blind writer_never_saw 110; notes-arm total 1+110+32+3+9+9 = 164; v2 slide 13 | Number correct; misleading | Pooled count of failed checks across 6 notes arms, with run 1's content counted in four arms (REPORT §4.2 withdrew "145/164" for exactly this). Per generation, over the 19 distinct requirements: never saw 7, 14, 7 of 19 (37%, 74%, 37%); in the notes 6, 1, 6. For runs 1 and 4, "never saw" is a minority. Use per-generation figures. |
| 8 | Complete note reached the agent: passed 42 of 42 | REPORT §4.5 table; v2 slide 14; aggregation.fully_covered_opened_or_pasted 60 cells, 25 trials, 8 requirements | Correct, needs caveats | 42/42 counts opened files only; with pasted notes it is 60/60. It is the requirement that was met, not the task. Only Word2Vec and DAPT, and observational (the agent chose to open). |
| 9 | Search 10/45, notes + search 8, notes 7, no memory 6 (3 on a later rerun); no difference statistically clear | summaries recomputed: search 10, searchnotes 8, run1 7, control 6, control2 3; DOWNSTREAM.md lines 142-146 | Correct | "Notes 7" is run 1; runs 3 and 4 got 4 and 8, so say so. control2 is a same-week fresh run, not a rerun; the drift check found no drift. Search vs control2 p = 0.078. |
| 10 | Input tokens per 45-trial set 143M to 155M across the four arms | recomputed: control2 152.9M, run1 155.1M, search 153.9M, searchnotes 142.7M | Correct | All other COMPUTE-B7 test-time table cells also match my recomputation (means, medians, minutes, hours). |
| 11 | "Neither changed what the agent spends at test time" | COMPUTE-B7 | Slightly strong | Say "did not detectably change". Per-task ratio for search ranges 0.40 to 2.07. |
| 12 | Writing notes took 22 min and about 4% of one set's input tokens | fm-gen-run1 result.json: agent_execution 11:21:31 to 11:43:18 = 21.8 min; 6,102,080 input tokens (5,980,893 cached); 6.10/155.1 = 3.9%; no delegation in tool_call_counts | Correct for run 1 | Omitted: fm-gen-run2 ran 6 h to an AgentTimeoutError and produced no notes. The real cost of dreaming includes failed writer runs, so mention it. Runs 3 and 4 were about 3% and 1.8%. |
| 13 | Search index took no model calls | build_sessions_index.py; sha256 matches | Correct | |
| 14 | Fixing the index raised "opened the right guide" from 0 to 5 of 6 | Claude slides deck (artifact b049b9a4) bug slide. Recomputed from hermes-session.jsonl skill_view names on awilix trials vs the skill holding the tier rule in each session: B-1..3 0/6; bfix B-4..6 5/6 (B-4 explicit opened swe-spec-implementation) | Correct; qualifier dropped; confounded | The deck says "on the release tasks" (the 6 awilix trials); the proposal drops this. The fix (ee0262a) also changed the writer's instructions and used three new writer sessions, so this is not the index alone. B-5's counts are from a rerun after a stalled session (68c5960). The bfix results are not yet written up in DOWNSTREAM.md or README. |
| 15 | Passes only from 0 to 2 of 18 | slice-results-bfix.json: B 0/18, Bfix 2/18 (word2vec B-4, awilix-explicit B-5) | Correct | |
| 16 | "The guides themselves got the rule wrong" | why slide | Overstated | Two of three guides were wrong; one had the right rule, and B-5 passed awilix-explicit. The section heading "did not open the right note" also contradicts the 5/6 result. |
| 17 | "This is Letta's 'bad dreams'" | verification.md §3.1 | Unsupported | Verification forbids presenting the "bad dreams" quote as verified. It exists only in a search-engine summary. |
| 18 | Letta says dreaming beats search when a strong model writes it | verification.md | Unsupported | Unverified; letta.com returns 403. Attribute it to the summary or drop it. Note that the Claude deck and v4 deck already quote "up to 1.4x", which is also unverified. |
| 19 | Hatchery "says search over raw logs is all you need" | Live hatchery.build post | Overstated | The post's thesis is that letting an agent query its event logs "achieves SOTA … and scales with intelligence". It concedes latency limits and proposes a three-tier design (cache, index, log). "All you need" is Letta's title. |
| 20 | Anthropic: notes + search 61%, search 53%, notes 48% | Live anthropic.com/engineering/components-of-agent-memory | Correct | 25 questions on a Stainless internal corpus; say so. |
| 21 | Hatchery: notes help weaker models +0.12 to +0.23 on CL-Bench, not frontier ones | Live post: Sonnet +0.227, Haiku +0.134, Luna +0.118, Sol +0.039, Terra −0.004, Opus −0.011 | Correct | +0.118 rounds to 0.12. |
| 22 | Table row: frontier models gain little from notes (Hatchery, Anthropic) | Anthropic post | Wrong attribution | Anthropic's frontier model gained from the wiki (61 vs 53; also wiki 87% vs search 73% on the Harvey merger task, per verification.md). Cite Hatchery only. |
| 23 | Leaderboard: self-written memory 4.4% vs 6.7% with none | Live frontiermemory.com | Numbers correct; overstated as evidence | 2/45 vs 3/45 is noise. The page does not label Kimi as a self-dream (inferred). Better evidence: dreamer scores range from 4.4% to 77.8%, and 6 of 28 dreamers score at or below no memory (6.7%). Search-only is also 6.7%. |
| 24 | R²-Mem and APEx use distilled experience to guide search | Live arXiv 2605.13486, 2609.02253 | R²-Mem correct; APEx loose | APEx uses procedural skills as priors for a deep-research Planner via test-time RL; its abstract does not say "search". |
| 25 | Persistent rules can reproduce their own errors (arXiv 2610.27406) | verification.md | Confirmed there | I did not check it live. |
| 26 | WikiTrace arXiv 2611.14320 | Live arXiv | Correct | Evidence-linked insights; submitted Nov 10, 2026. |
| 27 | OpenRouter: 91% of agentic input tokens are cache reads; about 94 input per output | Live openrouter.ai/state-of-ai/2026 | Correct; add the date | 91% is the week of Nov 9; 94:1 is agentic keys in November. |
| 28 | Elastic SOC: procedure baked in ahead of time cuts online reading, 43k vs 347k per alert | Live elastic.co post | Numbers correct; framing overstated | It compares methodology written inline (specialized macOS agent) with a single agent loading 14 skills on demand. Both are human-written procedure, so it is a delivery and architecture difference, not offline compute. n = 4 alerts, one run each; the post says the sample is small. |
| 29 | "No public source reports" the offline/online spend split | verification.md §2a | Overstated | Say "we found no public source". |
| 30 | Table: "Elastic and support vendors already do this" (strong-model-written procedure gated by an eval) | enterprise-split.md (AOPs, Fin Procedures, Elastic) | Overstated | Those are human-authored procedures; no source shows model-written procedure gated by an eval. |
| 31 | Eval generation: "No vendor does this yet" | compfly-blogs.md line 116: "no vendor I found" | Overstated | Patronus Percival claims episodic memory of failures (for debugging), and LangSmith lists it as a roadmap item. The body text "none of the rivals we checked" is fine. |
| 32 | CompFly memory across runs is drift comparison; learning only within a run | compfly-blogs.md line 25 | Supported by research note | Not checked live. |
| 33 | Our data has what none of them has: requirement-level audit and the compute each approach cost | Hatchery and the leaderboard report dream and task costs; Anthropic reports about 20K tokens saved per question | Overstated | Only the requirement-level audit is unique. |
| 34 | Caveats: 45 trials per arm, differences of 2 to 4 passes are noise; v1.1 has 750 runs, Hatchery's corpus 800 | DOWNSTREAM; verification.md | Understated | Search vs control2 was a 7-pass gap (10 vs 3) and still missed the bar (p = 0.078). |
| 35 | Fig 2 pending, pull job queued | causal-b7/ has scripts and an empty out/ | Plausible; check | I could not verify the queue state. Commit 96134e9 mentions "raw checks on 180 trials", so confirm whether the status is stale. Fig 4's file exists. |
| 36 | Sources: audit v2 has 27 slides | v2.pptx | Correct | |

### Required edits
1. **Thread 1:** stop leading with the pooled 455/742 (61%) figure. Use per-arm figures (20 to 27 of 45 trials per arm missed only in-task information) or distinct requirements (38 of 57). State that the share depends on the labels: under the strict labels it is 357/742 (48%). Replace "not memory problems" with "in the task, not missing from it".
2. **Thread 2:** replace "110 of 164" with per-generation distinct counts (never reached the writer 7, 14, 7 of 19). Limit "lost before retrieval" to the notes arms. State 60/60 (42 opened plus 18 pasted) with "two tasks, observational".
3. **Thread 3:** say which notes run scored 7 (run 1; runs 3 and 4 scored 4 and 8), and call control2 a same-week second run, not a rerun.
4. **Thread 4:** "did not detectably change". Add that one writer run (run 2) timed out after 6 h with no notes.
5. **Thread 5:** keep "on the two release tasks" and say the fix also changed the writer. Say "two of three guides had the rule wrong" and note that one pass came from the correct guide. Delete "Letta's 'bad dreams'", or attribute it as unverified.
6. **Angle:** remove Letta's substantive claim or mark it unverified. Rephrase Hatchery's position: raw-log search matches or beats specialised memory, plus a cache/index tier. Drop "compute each approach cost" as unique to us.
7. **Evidence and table:**
   - Remove Anthropic from "frontier models gain little from notes".
   - Replace the 4.4% vs 6.7% evidence with the dreamer range (4.4% to 77.8%, 6 of 28 at or below no memory).
   - Describe APEx as guiding planning in deep research, not search.
   - Recast Elastic as inline vs on-demand procedure, n = 4.
   - Drop "support vendors already do this" for model-written procedure.
   - Change "No vendor does this yet" to "none of the six we checked; Patronus and LangSmith come closest".
   - Change "No public source" to "we found no public source".
   - Date-stamp OpenRouter (week of Nov 9 / November 2026).
8. **Caveats:** change "differences of 2 to 4 passes are noise" to "even 10 vs 3 did not clear the bar set in advance (p = 0.078)".
9. **Sources:** add the bfix slice result (0/6 to 5/6 opens, 0/18 to 2/18 passes) to DOWNSTREAM.md or README before the blog cites it. It currently lives only in `~/fm-extract-20261116/.../slice-results-bfix.json` and the deck.

Key paths:
- ~/frontiermemory-experiment-20261024/docs/blog/PROPOSAL.md
- ~/frontiermemory-experiment-20261024/results/COMPUTE-B7.md
- ~/frontiermemory-experiment-20261024/results/failure-analysis/causal/out/stages.json
- ~/frontiermemory-experiment-20261024/results/failure-analysis/causal/out/successes.json
- ~/fm-extract-20261116/learnplus/slice/analysis-v1/slice-results-bfix.json
- ~/fm-extract-20261116/learnplus/sessions/B-*/memory/skills (used to identify the tier-rule skill)
