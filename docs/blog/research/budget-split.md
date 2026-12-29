<!-- Research report, 2026-12-29: build vs use cost and break-evens, harness memory cadence, model tier, eval-generation prior art (fuzzing, test generation, red teaming), proposed starting budget for an eval-generation loop. Pending the comprehensiveness review and number check. -->

## Dreaming vs test-time compute: build/use costs, harness cadence, model tier, eval-generation prior art, and a starting budget for CompFly (research 2026-12-28/29)

I read the six local files first and did not redo their work. Every page below was opened directly; nothing comes from search snippets. Three parallel forks covered items 2, 4A and 4B, and I spot-checked one load-bearing claim myself (the Codex config defaults, confirmed). No files were edited.

Access problems:
- haizelabs.com returned 403.
- letta.com returned 403 to earlier agents, so I did not retry it.
- The PyRIT old memory URL returned 404; I used the current microsoft.github.io page instead.
- The proactive-compute paper's per-model figures exist only as images, so I could not read them.

Source tags: [PR] peer-reviewed (venue confirmed), [arXiv] preprint, [V] vendor or official docs.

**Main finding.** Two sources measure break-even directly:
- Sleep-time compute: up to 2.5x lower cost per query at 10 queries per context.
- "Scaling Proactive Compute": 2–37 tasks, depending on study length.

Everywhere else, building memory costs between a few percent and a few dozen test runs' worth of inference. It pays only when the same context, target or procedure comes back many times, and when a strong model writes the memory. For eval generation, fuzzing and red-teaming give consistent lessons:
- Keep a minimized corpus or library.
- Consolidate in cheap periodic batches.
- Reserve a share of the budget for exploration that ignores memory.
- Trigger heavier work when discovery stalls.
- Admit only verified items.

No source measures the consolidation-vs-generation split for an eval or test-generation loop. The rule in section 5 is our proposal.

---

### 1. Build cost vs use cost, with break-evens

| Source | Offline build cost | Online cost per task/query | Break-even or ratio |
|---|---|---|---|
| **Sleep-time compute**, arXiv 2504.13171 (Apr 2025) [arXiv] | Sleep-time tokens; test-time tokens weighted t=10 because "latency optimized inference can be roughly 10× more expensive" | About 5x less test-time compute at equal accuracy | "Up to 2.5×" lower cost per query at 10 queries per context. With fewer queries per context it is "less favorable… in terms of total cost". Gains grow with how predictable the query is. No explicit break-even given. |
| **Scaling Proactive Compute**, arXiv 2612.00191 (30 Nov 2026, Stanford project page) [arXiv]. This is new: the earlier files did not have it, and it is the best direct evidence. | Amortized cost per task = P/n + T*_P | A 128k study matches a no-study solver given a 7x (StudyBench) or 15x (SWE-QA-Pro) larger test budget. A 16k study halves thinking; tool calls fall 46.9→4.5. | "9–11 tasks [to break even] at 16k against 13–37 at 64k." Harvey LAB studies all break even within 1.8–10.3 tasks. Total cost of 120 tasks falls 42–61%, e.g. a 32k wiki study takes it from $4.23 to $1.66. At a matched budget, accuracy rises 66.1→72.2% with a 27% cost cut, and break-even is 3.9 tasks (the 128k study takes 25.2). Returns diminish: new material is found "5–12× more slowly" after the first 1k tokens. One harm case: on Harvey, a 64k study made the solver stop early, −0.05 accuracy. |
| **DAEDALUS**, arXiv 2610.08048 (6 Oct 2026) [arXiv] | AppWorld memory: $109.7 with a GPT-5.4 writer; $67.2 with a GPT-5.4-mini writer | $3.2 per 168-task run (≈$0.019 per task), the same as no memory. MSR 44.3→60.2 (+15.9); with the mini writer, +6.9. | My arithmetic: the build equals about 34 test runs (about 5,700 task executions) and saves no inference, so it is pure capability spend at about $6.9 per MSR point (strong writer) vs $9.7 (mini). Against ACE, which reaches the same score at $7.6 per run, DAEDALUS pays back after about 25 runs, ignoring ACE's own build. No build cost is given for τ² or AutomationBench. |
| **ACE**, arXiv 2510.04618 [PR, ICLR 2026] | Offline on AppWorld: 357 rollouts / 9,517 s, vs GEPA's 1,434 / 53,898 s (−75.1%, −82.3%; now checked in the body, Table 4) | Online on FiNER: $2.9 vs Dynamic Cheatsheet's $17.7 (−83.6%). With GPT-5.1 caching, 91.8% of input is served from cache. | Longer playbooks do not mean proportionally higher serving cost once caching is on. |
| **LightMem**, arXiv 2510.18866 [PR, ICLR 2026] | Offline "sleep" update: 47–119k tokens per config | Online memory build: 25–35k tokens | My arithmetic on memory-maintenance tokens only (answering is excluded): offline is 60–83% of the total on LongMemEval and 5–10% on LoCoMo. |
| **Mem0**, arXiv 2504.19413 [arXiv] | Extraction cost **not reported**. Memory is about 7k tokens per conversation (Mem0g 14k; Zep over 600k). | 1,764 tokens per query vs 26,031 for full context; p95 latency 1.44 s vs 17.1 s | No break-even possible. |
| **AWM**, arXiv 2409.07429 [arXiv] | Induction cost **not reported**. Online induction runs after every task the evaluator judges correct. | 7.9→5.9 steps | None. |
| **AmpUp "Search Is Not Learning"** (11 Dec 2026) [V] | Note-building cost **not reported**. Writer is unnamed; notes come from 60 ALFWorld practice games and 454 graded ORCA runs. | Memory *cut* online cost: ALFWorld $0.0062→$0.0029 per game; ORCA $0.0329→$0.0242; CRMArena $0.0066→$0.0033. Haiku with notes vs Sonnet alone: 55.3% vs 40.2%, "$21 per thousand tasks instead of $517". | Any finite build cost pays back eventually, but no number allows the calculation. The companion post (15 Dec) has Haiku with Sonnet-written skills going 33.0→40.4%, above Sonnet with no skill (37.8%), at about 1/8 the cost per try. Pasting past runs raised failures 22%. |
| **Hatchery Part 1** (2 Dec 2026) [V] | Raw logs: $0 ingest. Wiki build cost not reported. | DolphinBench whole-run costs ÷ 600 (my division): raw logs ≈$0.008 per query vs Mem0 ≈$0.160 | None. |
| **FrontierMemory leaderboard v1.2** [V; Letta] | Dream cost $0.10–$325 (Opus 5.6 $249.25 → 77.8%; Fable 5.2 $325.22 → 75.6%; Neon $28.70 → 57.8%) | $0.38–0.54 per task (Kimi K3.1 Pro executor, low effort) | Illustrative only, because executors and effort levels differ. Against Hatchery Part 2's max-effort search with no dream (Opus 5.5 RLM 71.1% at $7.70 per task), the Opus 5.6 dream pays back after about 249/(7.70−0.50) ≈ 35 tasks. Against Neon at max effort (75.6% at $2.60), test-time compute wins on quality. Dream cost does not predict quality: GPT-6 Astra $96 → 13.3%; DeepSeek Flash $0.77 → 26.7%; Kimi self-dream $43 → 4.4%, below no-memory at 6.7%. |
| **Anthropic, "Components of agent memory"** (6 Nov 2026) [V] | Up to about 128M dreaming tokens | About 20k tokens saved per question, plus a quality gain (53→61) | My token-only arithmetic: about 6,400 questions to recover 128M tokens at equal price. |
| **Ours, COMPUTE-B7** | /learn: 2.7–6.1M input tokens, 20–24 min. Search index: 14 s, no model. | About 3.4M input tokens per trial; memory did not change test-time spend | A dream costs about 1–2 trials' worth of tokens, about 4% of a 45-trial set. It can only pay back through pass-rate gains. |
| **Red-team and test-gen** (forks) | AutoDAN-Turbo: about 60k development queries (as counted in AutoRedTeamer's Table 2). Fuzz4All: 2.3 min of a 24 h budget (≈0.16%). CoverUp: $399 full vs $75 without its feedback loop. | AutoDAN-Turbo: 6.72 vs about 52 queries per success. Fuzz4All: +33% coverage. CoverUp: 60.3% vs 34.0% coverage. | My arithmetic: AutoDAN-Turbo pays back after about 1,300 successful attacks (successes only, different attacker models). AutoRedTeamer's memory costs 82 development queries and pays back almost at once. |

### 2. How harnesses schedule and pay for memory (official docs; fork result, Codex rechecked by me)

| Harness | When memory is written or consolidated | Offline vs online cost |
|---|---|---|
| Claude Code | Auto memory is written during the session. Still no official dream. When MEMORY.md nears its limit, Claude is prompted to "merge or drop stale entries". | Online only. 200 lines / 25KB loaded at session start. |
| Anthropic Managed Agents Dreams | Started by an API call, 1–100 sessions per dream, written to a new store | Offline, standard token rates, "roughly linear" in sessions; minutes to hours. Not eligible for ZDR or HIPAA. |
| **OpenAI Codex** (config reference, opened by me) | Startup pass. Defaults: `min_rollout_idle_hours` 6 (allowed 1–48), `max_rollout_age_days` 30, `max_rollouts_per_startup` 16 (max 128), `max_raw_memories_for_consolidation` 256 (max 4096), `max_unused_days` 30, `min_rate_limit_remaining_percent` 25. Separate extraction and consolidation models. Off by default. | Offline, and skipped when quota is low. No token figures. |
| ChatGPT dreaming (4 Jun 2026) | Background; cadence not published | About 5x less compute to serve to Free users |
| GitHub Copilot Memory (15 Jan 2026, updated 12 Nov 2026) | Memories are checked against code citations when used. The team explicitly **rejected offline curation** as too complex and costly. 90-day default expiry (7–180); upvotes reset the clock. | Online. PR merge rate 83→90%, p<0.00001 |
| Devin | **Official dream about once a day, only when Devin is in use.** It merges notes, removes ones "no session has used", adds missed lessons. Memory drive with source and date tags. | Offline daily; cost not stated |
| Letta Code | Dreaming subagents, triggered by step count (docs example 25) or a compaction event; optional review pass "uses more model tokens" | Offline, alongside active work |
| Hermes (NousResearch) | Memory nudge every 10 user turns; skill nudge every 15 tool iterations. A background review fork runs when the machine is idle, or after 1,800 s at most. | About 1,300 tokens fixed per session. The review fork "can burn a meaningful share of total tokens"; on a cheaper model it is about 3–5x cheaper. Logged as `background_review`. |
| Windsurf (now under Devin docs) | Auto-memories during the conversation | "do NOT consume credits" |
| Cursor, OpenHands | Human-written rules and skills only. Cursor's docs URL now redirects to "Grok Build" (unverified beyond the redirect). OpenHands condenser: up to 2x lower per-turn cost. | Online |
| **Devin Security continuous red teaming**: the closest production analogue to CompFly | Diff scan by default. If nothing changed, it "completes cleanly without running… hunters". Earlier findings are reused only as leads to re-verify. Full scans monthly or quarterly. | Cheap deterministic reconnaissance gates the expensive generation |

Patterns:
1. Offline work always yields to serving: idle gating, quota thresholds, daily batches.
2. Raw evidence is kept and memories carry provenance.
3. Unused memories expire (30–90 days).
4. **No harness publishes an offline-vs-online token share.**

Corrections to the earlier notes: Copilot expiry is 90 days (not 28). Devin has an official daily dream. Letta's sleep-time work lives on as Letta Code dreaming.

### 3. Model tier and effort

- **Strong writer plus cheap executor is the best-supported pattern.**
  - DAEDALUS: a GPT-5.4 writer gives +15.9 vs +6.9 for GPT-5.4-mini, at 1.6x the build cost.
  - AmpUp: Haiku with notes beats Sonnet or Opus alone at 1/8 to 1/20 the cost.
  - MUSE: memory transfers from Gemini Flash to DeepSeek-V3.
  - DAEDALUS also finds a bank from another model family transfers ("a base agent does not need the bank of its own model family"; all 9 cross-family gains positive). Gains shrink when the baseline is already high (DeepSeek-V4-Flash at 80.6%: +3 to +8).
- **Dreamer quality dominates and weak dreams hurt.** On the leaderboard, with the executor fixed, results range from 4.4% to 77.8%. Kimi's self-dream (4.4%) scores below no memory (6.7%). This is the measurable form of Letta's "bad dreams" claim, whose own numbers remain unverified.
- **Strong executors gain little from wikis and can rely on search plus effort.**
  - Hatchery CL-Bench wiki deltas: Opus −0.011, Terra −0.004, Sol +0.039 vs Sonnet +0.227, Haiku +0.134.
  - Hatchery Part 2, max effort, search only: 55.6–75.6%.
  - In red-teaming, memory helps less against hardened targets: PLAGUE strategy memory adds +8.0 Bin-ASR against o3 but +0.8 against Opus 4.1.
- **Effort and test-time compute pay where a verifier exists.**
  - ReasoningBank MaTTS k=5 adds about 3 points over memory alone, at about 5x rollouts.
  - Agent S3 with a behaviour judge at N=10: +7 to +10.
  - Agent KB at 50 iterations with memory (46.7) beats 100 iterations without it (41.3).
  - The SOC paper finds more compute does not give better triage.
  - EnterpriseOps-Gym: thinking budget is near zero at low effort and plateaus or peaks at medium in some domains.

### 4. Eval and test generation: prior art

**Fuzzing** (fork 4A)
- **ClusterFuzz/OSS-Fuzz** [V]: the corpus persists, is minimized "once a day", backed up daily and cross-pollinated. Strategies are chosen by a multi-armed bandit. 5,000 fuzzers on 25,000 cores.
- **AFL++ docs** [V/OSS]: the only published budget rule, stated as shares of instances:
  - about 10% old-queue cycling;
  - power schedules split 40% explore / 20% exploit;
  - sync every 4 h or about a tenth of runtime;
  - for CI, "Keep the generated corpus, use afl-cmin and reuse it every time!";
  - `AFL_EXIT_ON_NO_NEW_EDGES` stops a run on a plateau.
- **Herrera et al., "Seed Selection for Successful Fuzzing"** [PR, ISSTA 2021]:
  - Minimized corpora beat empty, singleton and large ones.
  - Minimization is "a one-time upfront cost" (afl-cmin mean 25 min).
  - Suricata: 62,726 → 145 seeds.
  - Regression files in the provided corpus triggered 21 of 25 Magma bugs, some with no mutation.
  - The empty seed matched or beat minimized corpora in 9 cases (shallow bugs). The authors recommend an extra empty-seed campaign.
- **Klees et al., "Evaluating Fuzz Testing"** [PR, CCS 2018]: seed choice swings crash counts 1,000 vs 24, and rankings flip between 6 h and 24 h.
- **Seed scheduling** [PR]: AFLFast (CCS 2016) and Entropic (FSE 2020, "more than twice as fast" on half of 263 programs). EcoFuzz (USENIX Security 2020) treats scheduling as a bandit: 2.14x paths with 32% fewer executions.
- **LLM fuzzing:**
  - Fuzz4All [PR, ICSE 2024]: 0.16% of budget on prompt distillation gives +33% coverage. Inside a run, it keeps an example memory.
  - ChatAFL [PR, NDSS 2024]: grammar extracted once. The LLM is called only after 512 inputs with no new coverage, and failed prompts are capped.
  - TitanFuzz [PR, ISSTA 2023].
  - FuzzGPT [arXiv]: past bug-triggering programs used as memory.
  - OSS-Fuzz-Gen [V, 20 Nov 2024]: 272 projects, over 370k new lines covered, 26 vulnerabilities in already heavily fuzzed code, from a precomputed cross-project index. No cost published.

**LLM test generation** (fork 4A)
- **Meta TestGen-LLM** [PR, FSE 2024 industry]:
  - The existing suite is the memory: new tests only extend it, and every existing test is kept.
  - Filters, in order: builds, passes 5 of 5 runs, raises coverage.
  - In deployment about 4–5% of trials succeed; engineers accept 73%.
  - No cost reported.
- **Meta ACH** (arXiv 2501.12862, an FSE 2025 Industry submission):
  - Past faults seed new mutants. This is the closest analogue to CompFly.
  - 31,677 mutants → 571 tests that kill a mutant; engineers accept 73%.
  - No persistent store is described.
- **CoverUp** [FSE 2025 per arXiv comment]: the only dollars-per-coverage figure found:
  - $399 / 58.1M tokens for 60.3% vs $75 for 34.0%.
  - Reruns "build upon the test suite from the previous runs".
- **MuTAP** [arXiv]: surviving mutants are fed back into the prompt.

**Red teaming** (fork 4B)
- **AutoRedTeamer** [arXiv 2503.15754]: cleanest memory ablation, on GPT-4o.
  - With memory: ASR 0.69, 16 queries, 19k tokens.
  - Without memory: 0.43, 24 queries, 26k tokens.
  - Random attack selection: 0.12.
  - The abstract's "46% lower compute" is **not reproducible from the body**; don't cite it.
  - Memory "can be initialized with data from prior red teaming sessions".
- **ASTRA** [PR, ACL 2026]: a tiered library of 134 effective, 116 promising and 168 ineffective strategies.
  - Removing retrieval drops ASR 71.9→48.5% and raises queries per success 2.9→3.9.
  - Dropping the ineffective tier costs 6.5 points.
  - A library frozen on one benchmark transfers to another.
- **AutoDAN-Turbo** [PR, ICLR 2025 Spotlight]:
  - Library of 21–73 strategies.
  - It stopped producing new strategies after 3,000 iterations.
  - 6.72 vs about 52 queries per success (Gemma-7B attacker, successes only).
- **Rainbow Teaming** [arXiv]: an archive of 100 cells.
  - Each iteration costs 7 calls; a 2,000-iteration run takes about 2 days on 128–256 GPUs.
  - Archives keep about 50% of their ASR on a new target.
  - Fine-tuning on 1,500 archive prompts drops ASR 0.92→0.003, but a fresh run then reaches 39%.
- **AgentVigil** [arXiv]: indirect prompt injection fuzzing with a seed corpus and MCTS/UCB1 scheduling.
  - 0.71 vs 0.38 on o3-mini.
  - Transferred seeds score **below baseline** on GPT-4o (0.19 vs 0.25) and Claude-3.5 (0.04 vs 0.08).
- **PLAGUE** [PR, ICLR 2026]: +8.0 Bin-ASR on o3 vs +0.8 on Opus 4.1.
- **No memory:** PAIR (under 20 queries) and TAP (NeurIPS 2024).

**Tools and platforms that keep state** [V/OSS]
- garak keeps logs and a hit log but nothing steers new probes.
- PyRIT has a SQLite memory DB: a store, not a learner.
- promptfoo's `retry` strategy replays past failures against the same target, from the local DB only.
- DeepTeam resets its cases on each run.
- Giskard enriches datasets manually or as a service.
- Haize Labs: 403.
- LangSmith, Braintrust, Arize, Patronus, Galileo: nothing new since Dec 26 (Galileo/Cisco acquisition is unverified).

**Still open:** no source measures dollars per newly found failure, or distilled strategies vs raw-log search over past eval runs. No tool distils past eval runs into memory that steers the next round of generation.

### 5. Proposed starting budget for CompFly's eval loop (OUR PROPOSAL; sources noted in brackets)

**Memory layers**
- **L0 raw archive.** Every scenario, trajectory, verdict and agent-profile hash goes into a full-text or embedding index. No model cost [our 14 s index; Hatchery $0 ingest]. Always on; never replaced.
- **L1 regression corpus.** Failures that reproduce, minimized by root cause, replayed before each release [Herrera; TestGen-LLM; Golden Datasets].
- **L2 procedural memory (the dream).**
  - A tiered strategy library: effective, promising and ineffective strategies, with success rate and cost per strategy and agent profile [ASTRA; AutoRedTeamer].
  - Notes on agent profiles: which tools and agent classes are weak to which attack families.
  - Search recipes telling the generator what to query in L0. This is the "procedural memory steers search" hypothesis [R²-Mem, WikiTrace, ReasoningBank+MaTTS as neighbours].

**Spend rule**
1. **Dream budget: about 5% of the eval compute of the runs it digests; up to 15% for a cold start on a new agent class.** Anchors: our /learn at about 4% of a set; Fuzz4All 0.16%; LightMem LoCoMo 5–10%; DAEDALUS cold build ≈ 34 run-equivalents. Do incremental delta updates after every cycle [ACE] and a full dream on a trigger (item 4).
2. **Break-even gate before any full dream.**
   - Build L2 only if the same agent profile is expected to see at least ~10 more cycles, or at least ~30 for a long, expensive dream, before it changes. Proactive compute breaks even at 2–11 tasks for short studies and 13–37 for long ones; sleep-time compute needs about 10 queries per context.
   - Otherwise use L0 search plus L1 replay only.
3. **Online split per cycle (starting point, tune by bandit):**
   - About 60% exploits L2: mutate and recombine effective strategies.
   - About 25–30% explores with no memory: new families, empty-seed generation [AFL++ 40% explore; Herrera's empty-seed advice; OSS-Fuzz-Gen new target kinds].
   - About 10% replays L1 [AFL++ ~10% old-queue cycling].
   - Use a bandit over attack families to reallocate the shares [ClusterFuzz; EcoFuzz].
4. **Triggers for a full dream.** Any one of:
   - at least ~20 new reproduced failures since the last dream;
   - novel failures per dollar plateau for 2 cycles [ChatAFL; AFL_EXIT_ON_NO_NEW_EDGES; AutoDAN-Turbo's library plateau];
   - drift in the agent profile or model, which CompFly already detects.
   Run dreams in batch or idle time and skip them when serving budget is low [Codex 25% threshold, 6 h idle; Devin daily; Hermes idle].
5. **Gates before promoting a new library.** Write it to a new store [Anthropic Dreams]. Then on a held-out slice it must:
   - (a) re-find at least ~95% of L1 failures;
   - (b) not lower novel failures per dollar against both the previous library and the memory-free control arm;
   - (c) not raise the false-positive rate of the derived runtime rules on benign traffic [CompFly's own AgentDojo metric].
   Also:
   - Keep the ineffective tier and any "keep" rules [ASTRA; AmpUp].
   - Expire strategies unused for K cycles [Copilot 90 d; Codex 30 d; Devin].
   - Revalidate the library per customer before reusing it across customers, because transfer is weak or negative [Rainbow ~50%; AgentVigil].
6. **Model tier.**
   - Use a strong model for the dream and the library, and a cheap model for generating variants and judging at volume [DAEDALUS; AmpUp; leaderboard].
   - Never let the cheap model dream for itself [Kimi self-dream below no memory].
   - Against hardened frontier targets, shift toward test-time search: raise exploration to about 40–50% and add reflection and backtracking [PLAGUE; ASTRA on Claude].
7. **Metrics.** Report replayed and newly found failures separately, plus:
   - novel reproduced failures per dollar;
   - coverage of taxonomy cells [Rainbow archive];
   - rule precision on benign traffic;
   - cost per accepted test [CoverUp; TestGen-LLM].

Every percentage above is a prior to tune. None has been measured for eval generation. This is the gap a CompFly experiment could fill: a memory-free control vs L0-only vs L0+L1+L2, compared on novel failures per dollar.

### Not covered or unverified

- Not opened: MOpt, Google Big Sleep, FuzzBench seed reports, OpenHands project memory.
- Unknown: ChatGPT dream cadence, Codex default models, Letta default stepCount.
- Letta's "bad dreams" numbers remain unverified.
- AutoRedTeamer's 46% figure is unverifiable from the paper body.
- The proactive-compute per-model gains are only in figures I could not read.
- Comprehensiveness has not been checked by an independent agent. The coordinator asked for that, and it is still outstanding.

Local files read: /home/csgrad/vbork001/frontiermemory-experiment-20261024/docs/blog/research/{enterprise-split,compfly-blogs,workflow-evidence,workflow-verification,verification}.md and /home/csgrad/vbork001/frontiermemory-experiment-20261024/results/COMPUTE-B7.md.