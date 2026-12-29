<!-- Research report, 2026-12-29: does procedural memory steer search, effects on inside/outside-task misses, bad dreams and measured mitigations. Pending the comprehensiveness review and number check. -->

## Mechanism and failure modes for "dream procedure, search facts, procedure steers search"

I read the local files first and did not redo them. Every number below comes from the primary page I opened on 2026-12-28/29 unless it is marked (mem). Source tags: [V] vendor post, [PR] peer-reviewed, [arX] arXiv preprint with no venue listed. I edited no files.

### 0. The two posts, read again

**Letta, "Is trajectory search all you need for agent memory?"** I fetched https://www.letta.com/blog/is-search-all-you-need/ and https://www.letta.com/research/ once each, normally. Both returned 403. docs.letta.com/agent-sdk/memory has only dreaming configuration: trigger off / step-count / compaction-event, and either a reminder or a background subagent. It has no results and no guidance. The only description of the content is in search-engine and secondary summaries (Leadbay profile, search snippets). Those say:
- the dreaming arm had "direct trajectory search removed for a clean comparison";
- "dreaming is a significant improvement over raw trajectory search" for end-task results;
- "trajectory search is better than 'bad dreams' produced by weaker models";
- trajectory search "has saturated recall benchmarks".

On that evidence the post does pit the two against each other by design (separate arms), and no source says it tested the combination. Treat it as unverified. Quote the title only.

**Hatchery Part 1** [V], https://hatchery.build/blog/the-bitter-lesson-for-agent-memory. It does not really pit them against each other. It concedes a hybrid in which the consolidated layer serves search:
- "The goal of a memory store is to maximise the epistemic value of search over an event log."
- L0 hot cache / L1 "high scent pointers into the event log, one hop" / L2 the lossless log. This is not implemented.
- "Wikis act as a scaffold for weaker models, while stronger models reconstruct what they need better from the raw event log."
- It cites sleep-time compute: precompute when queries are predictable, test-time compute when they are not.
- Its own wiki failure is procedural. Sonnet's notes "hadn't saved the correct column to look at post-migration."
- "Information scent also prevents the class of problem where an agent gives up search too early." This is the closest the post comes to "procedure steers search".

**Hatchery Part 2** [V], https://hatchery.build/blog/generating-retrieval-algorithms-at-test-time:
- It never mentions dreaming or wikis. The only consolidation is 2–3 sentence session summaries from gpt-oss-120b, used as an entry point.
- RLM vs direct tools: Hydrogen 55.6→64.4, Opus 5.5 55.6→71.1, Neon 68.9→75.6, at equal cost.
- The gains come from search strategies the model discovered at test time:
  - Neon generated "synthetic vector queries based on the user's style" and passed 2/3, where vanilla failed every trial after 9–19 topic queries;
  - Opus contrasted accepted and rejected runs and passed 3/3 vs 1/3.
- It does not break down the remaining misses.
- It closes on our hypothesis as an open question: "What would be possible if models discovered algorithms at test time, saved and improved them across tasks?"

**Net:** only Letta, and only per the secondary summaries, sets the two up as opponents. Hatchery and Anthropic both describe consolidated memory as a map or index for search.

### 1. Same-paper ablations: procedure only, search/retrieval only, both, procedure steering search

| Paper | none | procedure only | raw retrieval / search only | both | procedure steering search |
|---|---|---|---|---|---|
| ExpeL [PR, AAAI-24 (mem); arXiv page shows no venue], arxiv.org/abs/2308.10144 | HotpotQA 28 / ALFWorld 40 | 36 / 50 | 31 / 55 | **39 / 59** | – |
| APEx [arX] 2609.02253 (deep-research QA, 4-dataset average) | 59.4 | skills 67.7 | trajectory memory 66.4 | **69.5** | skills gate the planner and add an RL alignment reward. Search behaviour is not measured, only tokens (−36.8%) |
| Anthropic, components of agent memory [V] | – | wiki 48% | search 53% | **61%**, about 20K fewer tokens per question | wiki is "a map it can use to sift through its memory". Gain only on cross-document questions; none when the answer is text-searchable in one document |
| **T²-Cache [arX, Dec 2026] 2612.24730**: Search-R1 3B / 7B, Macro EM | 25.1 / 32.5 | – | raw trajectories 26.2 / 33.8; Reflexion 27.1 / 34.2 | – | **gated procedural cards 32.0 / 38.1**; inserted on about 48% of queries; fewer tool calls on 11 of 12 agents |
| R²-Mem [arX] 2605.13486 (LoCoMo) | GAM 45.77 F1 (Qwen-7B) | – | – | – | **51.35**. Planning and reflection experience guide query decomposition and tool choice. Search iterations −20.2%, tokens −12.9% (Qwen-3B). Removing either bank lowers most categories. There is no "no experience" row in the ablation |
| WikiTrace [arX] 2611.14320, 8 suites | 79.5 | insights only 87.0 | – | **insights + descent to source trajectories 90.2** | descent happens in 22% of easy-task runs and 44% of hard-task runs |
| **Anti-Persistence [arX] 2610.27406, counter-example** | ReAct | abstraction memory 49.0 avg | trajectory memory 53.5 avg | **joint memory 49.3, worse than trajectories alone in 7 of 9 settings** (Llama-4-Scout ALFWorld 33.3 vs 41.6) | per-task guidance built from raw trajectories and then discarded: 59.9 |

So "both beats either" holds when the procedural layer is curated, gated or linked to its sources: ExpeL, APEx, Anthropic, WikiTrace, T²-Cache. Naive persistent joint memory can do worse than trajectories alone, as in 2610.27406. That matches our notes+search 8 vs search 10. No paper runs a both-arm where procedure is restricted to steering search on agentic multi-source tasks.

### 2. Does procedure fix misses where the information was already available?

**Supporting**
- **Read-Gate**, 2608.02011 [arX]. A procedural rule, "read after search, before finalizing", gives +14.9 to +19.9 accuracy on trajectories that would otherwise skip reading, and +3.2 to +9.4 overall. A larger thinking budget did not increase how much evidence the agent inspected.
- **Naming the authoritative source**, 2610.26836 [arX]. "Naming the authoritative output" gives +6.3 to +7.9 for three GPT models. They had lost 7.9–11.3 points through "evidence substitution", answering from their own files instead of the report.
- **Stale constraints**, 2608.25553 [arX]. Agents check the provenance of a settled-looking constraint in only "about one episode in five", and make stale decisions in about 75% of episodes. A one-sentence, target-blind rule that favours memories which limit the tempting action recovers +89.3 points. A content-free freshness cue does nothing.
- **Policy-bound tasks where the policy is in context.** On τ²-retail, distilled playbooks lift 57.5 to 64–70.5 (DAEDALUS 2610.08048 [arX]). The think tool helps only when paired with a domain-example prompt (table 0.332→0.584; the source contradicts itself, see workflow-verification).
- **EnterpriseOps-Gym** [arX]. Oracle human plans give +14 to +35. This is an upper bound, not memory.
- **"Lost in the middle"** [PR, TACL], 2307.03172. Models under-use information in the middle of long inputs. This is the mechanism procedure would need to counter.

**Against**
- **The Regression Tax**, 2607.22520 [arX], nearly 6,000 runs. Skills hurt through three channels:
  - "skill description osmosis": behaviour changes when the skill is merely in context, even if never invoked;
  - "grounding displacement": the procedure overrides how the agent reads its inputs, which is an in-task harm;
  - "verification displacement": the procedure suppresses checks the agent would otherwise run.
- **SkillsBench**, 2602.12670 [arX]: 16 of 84 tasks got worse with curated skills.
- **Our study:** notes did not reduce inside-task misses (41–54 per arm vs 43 with no memory).

No paper splits misses into inside-task vs outside-task.

### 3. Bad dreams, and which mitigations have measured effects

**Harms**
- **Weak or self-written procedure does not help.** SkillsBench: "Self-generated Skills provide no benefit on average… models cannot reliably author the procedural knowledge they benefit from consuming." Curated skills add +16.2 pp. ExpeL: GPT-3.5 insights 32 vs GPT-4 insights 39 on HotpotQA, and human insights 32. FrontierMemory leaderboard: Kimi dreaming its own memory 4.4% vs no memory 6.7%.
- **Distilled methods fall below no memory.** DAEDALUS AutomationBench (these are DAEDALUS's own reimplementations): no memory 31.7, ReasoningBank 19.1, ACE 26.3, ExpeL 42.6. The paper offers no explanation.
  - AppWorld (DAEDALUS): heuristics from exploration only 35.7 vs 44.3 with no memory; the bank peaks at 90 sessions and declines at 140; repeating heuristics already in context 50.0 vs 54.3 deduplicated.
  - AWM on Claude-3.7 WebArena: 40.8 vs 41.7 with no memory (ReasoningBank Table 1).
- **Context collapse** (ACE, 2510.04618, ICLR-26): a context of 18,282 tokens and 66.7 accuracy rewritten to 122 tokens and 57.1, below the 63.7 baseline. Without ground-truth labels, online FiNER drops to 67.3 vs 70.7.
- **Consolidation decay** (2605.12978 [arX]):
  - utility rises, then falls, sometimes below no memory;
  - streaming updates lose 17–38 points vs consolidating the whole pool at once;
  - named causes: misgrouping, abstraction stripping applicability conditions, overfitting;
  - a weaker updater degrades a strong memory.
- **Error reproduction** (2610.27406): errors regenerate through abstraction → execution → re-abstraction, and deleting a rule does not delete its descendants.
- **Memory-induced degradation** (WikiTrace): 52% of the tasks memory broke traced to an item the agent followed, most often a wrong one (20%).
- **Mis-scoped experience** (CAVE-Mem 2610.00238 [arX]): relevant-looking experience gets applied outside the conditions where it helps.
- **Poisoning:** OEP 2605.18930 reaches over 50% attack success on GPT-4o under LLM auditing. MemForm 2610.14431 finds susceptibility at every formation interface, including consolidation order.

**Mitigations with measured effects**
1. **Gate each rule with a paired with/without test.** T²-Cache: correct-to-wrong flips go from 5.5–6.1% (raw trajectories, always on) to 1.6–2.1%, and EM rises by +5.8 to +6.9. DAEDALUS: adding failure-triggered revision plus repeated-success validation moves 54.5→59.0, but generation cost rises from $46.6 to $210.4 and the two changes are confounded. DAEDALUS counterfactual replay: 66.7→77.0, 95% CI [2.1, 18.5].
2. **Provenance links with descent to the source run.** WikiTrace: regression 6.5%→4.5%, success 87.0→90.2, at about 1.17× the test-time cost of insights alone.
3. **Small, selected, focused memory.**
   - 2611.26361 [arX]: 39.9 baseline → 51.2 with all 199 guidelines → 55.4 with about 29 selected. The abstract does not say how the subset was selected.
   - SkillsBench: focused skills of 2–3 modules beat comprehensive documentation.
   - Memento [arX]: best at K=4 cases; "a small, high-quality memory".
4. **Do not persist abstractions; regenerate them per task from raw trajectories.** Anti-Persistence: discarding beats persisting in every one of the four settings tested; Llama ALFWorld 26.7→54.7.
5. **Keep raw episodes and consolidate in batch, not as a stream** (2605.12978). Agents allowed to retain episodes reached double the accuracy of agents forced to consolidate.
6. **Incremental delta updates with deduplication** (ACE). The specific effects are in the appendix, which I did not read.
7. **Consensus validation against poisoning.** A-MemGuard [PR, ICML-26] cuts attack success by over 95%, but a flooding attack (FARMA, 2607.05029) defeats it.

I found no measured effect for versioned stores alone. Anthropic's Dreams API writes to a new store by design, but publishes no numbers on that.

### (a) Verdict on each link of the hypothesis

| Link | Verdict | Best evidence |
|---|---|---|
| Writing procedure ahead helps | **Supported when a strong or curated writer is used or the procedure is validated; mixed for self-written or weak writers** | SkillsBench +16.2 curated vs ~0 self-generated (arxiv.org/abs/2602.12670) [arX]; APEx skills 67.7 vs 59.4 [arX]; Hatchery CL-Bench wiki +0.12 to +0.23 for weak models, about 0 for frontier [V] |
| Search for facts helps | **Supported, but depends on effort and model** | Anthropic search 53% [V]; Hatchery Part 2: search arms 55.6–75.6% at max effort [V]; leaderboard (Kimi, low effort): search 6.7% = no memory 6.7% |
| Procedure steers search | **Supported for QA and memory search; untested on agentic multi-source tasks; our data points the other way (substitution)** | T²-Cache 25.1→32.0 with fewer tool calls (arxiv.org/abs/2612.24730) [arX]; R²-Mem −20.2% iterations, +5.6 F1 over GAM (arxiv.org/abs/2605.13486) [arX]; our arms: notes+search searched in 16/45 attempts vs 21/45 for search alone |
| Lifts inside-task misses | **Mixed and indirect; nobody has measured the split** | For: Read-Gate +3.2 to +9.4 (2608.02011), naming the authoritative source +6.3 to +7.9 (2610.26836), constraint rule +89.3 (2608.25553), all [arX]. Against: grounding and verification displacement (2607.22520) [arX]; our null result |
| Lifts outside-task misses | **Supported for QA memory search; untested for agentic tasks** | R²-Mem on LoCoMo; Memento out-of-distribution +4.7 to +9.6 [arX]; Hatchery Part 2's strategies recovered preferences found only in past runs, but at test time with no memory [V] |
| Risk of bad dreams | **Strongly supported** | SkillsBench self-generated ~0; DAEDALUS ReasoningBank 19.1 and ACE 26.3 vs 31.7 with no memory (2610.08048); 2605.12978; 2610.27406 joint memory below trajectories in 7/9 settings; ACE collapse 57.1 vs 63.7 |

### (b) Design rules the evidence supports for "tuned to each other"

1. **Write procedure as search and verification steps, never as answers.** T²-Cache's five fields are a good template: Trigger, Action (ordered search and verify steps), Avoid, Stop, Evidence, with entities and answers removed. Requiring Stop and Evidence fields is the direct answer to our substitution problem and to verification displacement.
2. **Every rule carries its applicability conditions and links to its source runs, and the agent may descend to the raw log.** Support: WikiTrace, CAVE-Mem, and 2605.12978 on stripped conditions.
3. **Gate both the write and the injection.** Admit a rule only after a paired with/without check (T²-Cache, DAEDALUS). Inject at most a few rules per task, and abstain on about half of tasks.
4. **Keep the procedural layer small**, roughly 30 rules or fewer, in 2–3 focused modules, and deduplicate.
5. **Spend dreaming compute on the writer, not the executor.** Use a strong writer and a cheap executor (SkillsBench, ExpeL GPT-4 vs GPT-3.5, the leaderboard). For frontier executors, expect little gain from notes and put the budget into test-time search (Hatchery).
6. **Encode "which source wins" and "check constraints first" explicitly.** These are single-sentence rules with large measured effects (2610.26836, 2608.25553).
7. **Consolidate in batch over raw logs that are kept, or build guidance per task and throw it away.** Do not stream re-abstractions (2605.12978, 2610.27406).
8. **Instrument the coupling.** Track search calls per task, recall of the evidence trajectories, and correct-to-wrong flips against the search-only arm. If notes lower the search rate without raising accuracy, they are substituting for search, which is what our 16 vs 21 suggests.

### (c) Gaps

- No paper reports misses split into inside-task vs outside-task.
- No paper ablates a procedural-only dream against a full dream.
- No study measures whether notes change search behaviour on agentic enterprise tasks; T²-Cache and R²-Mem cover QA only.
- Nobody tests whether gating or provenance rescues a weak writer. Every gated system above used a separately trained or stronger selector or evaluator: GPT-4o in R²-Mem, a DeBERTa selector in T²-Cache.
- No study gives a dreaming-budget vs test-time-budget curve on the same model and the same tasks.
- Letta's post is still unreadable.
- Most of the evidence is arXiv preprints from 2026. Several of the key numbers (Regression Tax, MemForm, MEMTRIM 2610.07311) are abstract-only or have no numbers.
- Where I read less than the whole paper:
  - **Not read:** the WikiTrace, APEx and 2605.12978 bodies past the first 100K characters, and the ACE appendix.
  - **Abstract only:** SkillsBench, Read-Gate (2608.02011), evidence substitution (2610.26836), stale constraints (2608.25553), Regression Tax (2607.22520).
  - **Not re-checked:** the ExpeL venue is from memory, because the arXiv page shows none.