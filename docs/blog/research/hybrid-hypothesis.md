<!-- Compiled by a research agent on 2026-12-26 from public web sources. Corrections from the independent check are in verification.md and override this file where they disagree. -->

# Hybrid memory research: dreaming for procedure, search for facts

## Summary

**Verdict:** The broad idea of combining consolidated notes with search over raw logs has already been done and measured. Restricting dreaming to *procedural / search-strategy* content, then testing whether that reduces both in-task and out-of-task misses, has not been published as far as I could find. The closest prior work is R²-Mem, APEx, ExpeL, Anthropic's wiki-plus-search result and Hatchery's three-tier design. On FrontierMemory the idea is worth testing, but the evidence on whether it would work is mixed.

**What I could not read:** I could not read the Letta Dec 4 post itself. letta.com returns 403 (a Cloudflare challenge). The Wayback Machine has no snapshot, and r.jina.ai returned 404 for the slug I guessed. Everything I report about it comes from secondary sources and is marked as such. Numbers marked (mem) come from my own knowledge of well-known papers; I did not re-fetch those papers this session.

---

## (A) The two posts

### Hatchery, "The bitter lesson for agent memory" (A. Kumar, 2 Dec 2026)
Read in full: https://hatchery.build/blog/the-bitter-lesson-for-agent-memory

**Setup**
- Every turn is appended verbatim to an immutable SQLite event log. There is no encoding or consolidation step.
- Retrieval is agentic, through FTS5 and SQL tools (`sessions_list/search/read/query`).
- A "dreaming" variant adds a reflection agent that writes wiki pages after each task, which the post says follows Anthropic's approach.
- Models: GPT-6 Luna, GPT-6.1 Terra and GPT-6.1 Sol, plus Opus, Sonnet and Haiku 5.5 on CL-Bench. The model naming is inconsistent within the post.

**What it measured**
- **DolphinBench (600 tasks):** raw logs 85.7% at $4.73, against Graphon 84.0%, Supermemory 83.0%, Mem0 70.7% ($96), Hindsight 69.5%, Honcho 68.5% and built-in memory 65.7%. Some baselines are self-reported.
- **LongMemEval:** V1-S 94.6%, V1-M 92.2%, V2 79.8% (AgentRunbook-C, which greps transcripts, scores 81.2%).
- **Scaling with model strength:** raw-log scores rise with the model, from Luna to Sol: BEAM-10M 53.2 to 67.0, LME-V1-M 81.4 to 92.2. Raw logs beat bare 500K in-context learning at about 8 to 10 times lower cost.
- **CL-Bench `database_exploration`, raw logs vs raw logs + wiki:**

| Model | Raw logs | Raw logs + wiki | Change |
|---|---|---|---|
| Opus 5.5 | 0.768 | 0.757 | −0.011 |
| Terra | 0.727 | 0.723 | −0.004 |
| Sol | 0.676 | 0.715 | +0.039 (within noise) |
| Luna | 0.442 | 0.560 | +0.118 |
| Sonnet 5.5 | 0.407 | 0.634 | +0.227 |
| Haiku 5.5 | 0.293 | 0.427 | +0.134 |

**What it argued**
- Compression guesses future queries and loses information, so compression should be deferred to query time.
- "Wikis act as a scaffold for weaker models."
- It proposes memory as a **cache plus index** over the log: L0 a hot cache, L1 high-scent pointers or episode summaries, L2 the immutable log. It does not implement this.
- It cites Letta's sleep-time paper: precomputing helps when queries are predictable.

**On combining:** It treats the hybrid as the eventual design (cache and index layered on the log). It leaves open what consolidation should store.

**Part 2, "Generating retrieval algorithms at test time" (23 Dec 2026), on FrontierMemory itself**
https://hatchery.build/blog/generating-retrieval-algorithms-at-test-time
- Setup: an SQLite log of 48,105 events with FTS5 and vector search, plus 2–3 sentence session summaries as a coarse-to-fine entry point. 3 runs × 15 tasks, max effort.
- Recursive LM (a code REPL with sub-model calls) against vanilla tool calls:

| Model | Vanilla | RLM |
|---|---|---|
| Hydrogen | 55.6% | 64.4% |
| Opus 5.5 | 55.6% | 71.1% |
| Neon | 68.9% | 75.6% |

- Cost is about the same; the RLM puts 20–40% fewer tokens into the root context.
- Emergent strategies it observed: generating queries in the user's own phrasing, and contrasting accepted against rejected runs.
- It explicitly leaves open whether agents could save and reuse the retrieval algorithms they discover ("remember how to remember"). That is your hypothesis, stated as an open question by a competitor.

### Letta, "Is trajectory search all you need for agent memory?" (Dec 2026)
I could **not** read the body. These are the sources I could reach:
- Letta's research index blurb, seen as a search snippet of https://www.letta.com/research/: "Using FrontierMemory to compare trajectory search against dreaming across reasoning levels and memory models."
- A third-party excerpt of Letta's social post, not verifiable against the original:
  - Setup: the trajectory-search arm gets past trajectories as local files with an instruction to search them. The dreaming arm gets dreamed memory, "with direct trajectory search removed for a clean comparison."
  - Claim: "for end-task improvement, dreaming is a significant improvement over raw trajectory search. However, since dreaming and self-improvement are still frontier capabilities, trajectory search is better than 'bad dreams' produced by weaker models."
- Related numbers I did read, from the FrontierMemory leaderboard v1.2 (https://frontiermemory.com/; task model Kimi K3.1 Pro at low effort):
  - **Search only 6.7% = no memory 6.7%**; gold memory 91.1%.
  - Opus 5.6 dreams 77.8% ($249 to dream). Gemini 4 Neon 57.8%.
  - Kimi dreaming its own memory scores **4.4%, below no memory**. Several weak dreamers land at 6.7%.

**On combining:** Based on the excerpt, the post kept the arms *separate* on purpose. Nothing I found says it tested a combination.

**Note on search:** Search alone is worthless at low effort with Kimi (leaderboard) but strong at max effort with frontier models (Hatchery Part 2). How much search is worth depends heavily on test-time compute and model strength.

---

## (B) Literature table

| Work | Memory type | Compute | Key result (measured) | Link |
|---|---|---|---|---|
| CoALA (2023) | Taxonomy: working / episodic / semantic / procedural | – | Framework only | arXiv 2309.02427 |
| MemGPT (2023) | OS-style tiered context | Online | Paging memory in and out of context (mem) | arXiv 2310.08560 |
| Sleep-time compute (Letta, 2025) | Precomputed context | **Offline** | About 5× less test-time compute for the same accuracy on stateful GSM/AIME; gains track how predictable queries are (mem) | arXiv 2504.13171 |
| Reflexion (2023) | Episodic verbal reflections | Online | HumanEval 91% pass@1 (mem) | arXiv 2303.11366 |
| ExpeL (2023/AAAI-24) | Insights (procedural) **+ retrieved trajectories** (episodic) | Offline gathering, online recall | Gains grow with experience; the paper's ablations credit both parts (mem; the abstract confirms both are used) | arXiv 2308.10144 |
| Voyager (2023) | Skill library (code) | Online | About 3.3× more unique items in Minecraft (mem) | arXiv 2305.16291 |
| Agent Workflow Memory (2024) | Procedural workflows | Offline + online | +24.6% / +51.1% relative on Mind2Web / WebArena (mem) | arXiv 2409.07429 |
| Dynamic Cheatsheet (2025) | Procedural / strategy notes | Online | Large gains, e.g. Game of 24 with GPT-4o (mem) | arXiv 2504.07952 |
| Mem^p (2025, ACL-26) | Procedural (scripts + trajectories) | Offline build, online update | Rising success on TravelPlanner and ALFWorld; memory transfers from strong to weak models | arXiv 2508.06433 |
| ReasoningBank (ICLR-26) | Strategy items from successes and failures | Online + test-time scaling (MaTTS) | WebArena 17.1 → 24.1 (AWM 21.4) | arXiv 2509.25140 |
| ACE (2025) | Evolving playbook (procedural) | Offline / online | AppWorld 42.4 → 59.4 with DeepSeek-V3.1 | arXiv 2510.04618 |
| LEGOMem (2025) | Procedural, multi-agent | Offline | Orchestrator memory matters most (OfficeBench) (mem) | arXiv 2510.04851 |
| Memento (2025) | Case-based episodic | Online | Strong GAIA / DeepResearcher results (mem) | arXiv 2508.16153 |
| A-MEM (2025) | Zettelkasten semantic | Online | Linked notes (mem) | arXiv 2502.12110 |
| Zep / Graphiti (2025) | Temporal knowledge graph | Online ingest | DMR 94.8; LongMemEval gains (mem) | arXiv 2501.13956 |
| Mem0 (2025) | Atomic facts | Online ingest | LoCoMo claims (mem); 70.7% on DolphinBench per Hatchery | arXiv 2504.19413 |
| MIRIX (2025) | Six types including procedural and episodic | Online | (mem) | arXiv 2507.07957 |
| Evo-Memory (2025/26) | Benchmark; ExpRAG / ReMem | Streaming | Abstract gives no numbers | arXiv 2511.20857 |
| Auto-Dreamer (May 2026) | Learned offline consolidator (GRPO) | **Offline, trained** | +7 on ScienceWorld with a 12× smaller bank; transfers to ALFWorld / WebArena | arXiv 2605.20616 |
| **R²-Mem (May 2026)** | **Reflective experience that guides memory *search*** | Offline distill, online guide | Up to +22.6% F1, −12.9% tokens, −20.2% search iterations | arXiv 2605.13486 |
| **APEx (Sep 2026)** | Procedural skills as priors for a deep-research planner, plus trajectory memory | Offline + test-time RL | +3.0 over the best memory baseline across 7 benchmarks | arXiv 2609.02253 |
| TierMem (2026) | Summary index with provenance pointers to raw log | Online | Escalates to the raw log when a sufficiency check fails | arXiv 2602.17913 |
| MemForest / H-Mem (2026) | Hierarchical summaries over raw events | Online | Coarse-to-fine retrieval | arXiv 2605.23986, 2605.15701 |
| Agent-native memory eval (2026) | Raw vs consolidated | – | Raw long-context beats most memory systems on time-dependent queries | arXiv 2606.24775 |
| LongMemEval-V2 / AgentRunbook (2026) | Environment experience from trajectories | Online agentic | AgentRunbook-C (coding agent over files) 74.9 / 70.1 | arXiv 2605.12493 |
| Anthropic "Components of agent memory" (Nov 2026) | Transcripts → notes → wiki → injected context; dreaming | **Offline** | **Wiki+search 61% vs search 53% vs wiki 48%** (Stainless, 25 questions; about 20K tokens saved per question); Harvey merger questions: wiki 87% vs search 73% | anthropic.com/engineering/components-of-agent-memory |
| AmpUp (Dec 2026, vendor) | Notes learned from graded runs + log | Offline | ALFWorld 79.1 / 82.8 (BM25) / 97.8 (notes); CRMArena SQL 57.6 → 76.7 with notes | ampup.ai/blog/search-is-not-learning |
| Search-R1 / ReSearch / DeepResearcher (2025) | Learned retrieval *policy* (in weights) | Training | RL-trained search beats RAG baselines (mem) | arXiv 2503.09516, 2503.19470, 2504.03160 |
| RAPTOR / HippoRAG / GraphRAG (2024) | Consolidated summaries or graph that guide retrieval | Offline indexing | Summary trees and graphs improve multi-hop retrieval (mem) | arXiv 2401.18059, 2405.14831, 2404.16130 |

**Harm and risk**

| Work | Finding | Link |
|---|---|---|
| Experience-following (2025, ACL-26) | Agents copy retrieved records, errors propagate; selective add and delete helps | arXiv 2505.16067 |
| More Memory, Worse Agents (Oct 2026) | Errors in stored abstractions regenerate through abstract → execute → re-abstract. Fix: keep raw trajectories, rebuild guidance per task and discard it after. The abstract claims the best held-out success at the lowest cost | arXiv 2610.27406 |
| How much should an agent remember? (Nov 2026) | gpt-oss-120b: 39.9% baseline, 51.2% with all 199 guidelines, **55.4% with about 29 selected**. "The right amount of memory is a property of the model." One high-support guideline backfired; provenance was lost in consolidation | arXiv 2611.26361 |
| OEP (2026) | Poisoning with locally correct but non-transferable experiences, >50% success | arXiv 2605.18930 |
| AgentPoison (2024), MINJA (2025) | Memory / RAG poisoning attacks (mem) | arXiv 2407.12784, 2503.03704 |
| Context Rot (Chroma, Jul 2025) | Reliability drops as input grows, across 18 models | research.trychroma.com/context-rot |

---

## (C) Verdict on the hypothesis

**Already done in part.**
- Combining distilled insights with retrieved episodes is old (ExpeL 2023; Mem^p's script-plus-trajectory variant).
- Consolidation as an index over raw logs has been proposed (Hatchery L0–L2), built (TierMem, MemForest, H-Mem; Hatchery Part 2's summary layer) and measured favourably (Anthropic: wiki+search 61 beats either alone at 53 and 48).
- Experience that teaches *search behaviour* exists for memory search (R²-Mem) and deep research (APEx).

**Not done, as far as I found.** Nobody has:
1. restricted dreaming to procedural / search-strategy content while leaving facts to search, as an ablation against full dreaming;
2. measured the effect separately on in-task (discovery) versus out-of-task (past-experience) misses;
3. measured whether procedural notes change search behaviour itself (queries, sources, conflict resolution);
4. done this with a weak local writer on FrontierMemory, where Letta's "bad dreams" are most likely.

That combination is a novel, publishable framing. Hatchery Part 2 names (2) and (3) as open.

**Supporting evidence**
- Your audit: 61% of misses are search, discovery or conflict-resolution failures, which is what procedural guidance targets. Your 42/42 result with complete notes shows the content works when it reaches the agent. The loss happens at the writer's coverage, and search can cover facts without the writer.
- Hatchery CL-Bench: wikis help weak and mid models by +0.12 to +0.23, and Qwen 27B is in the weak tier.
- Hatchery Part 2: the gains came from *strategy* (style-matched queries, accepted-vs-rejected contrasts), and these are storable procedural knowledge.
- R²-Mem: distilled search experience cuts iterations by 20% and raises F1.
- Anthropic: the combination beats either component.
- Mem^p: procedural memory transfers across models.
- Sleep-time compute: precompute pays off when queries are predictable. Procedural knowledge (where things live, which source wins) is more stable across tasks than facts.

**Opposing evidence**
- Your own run: notes+search (8/45) below search alone (10/45), though not significant.
- Letta, secondary source: "bad dreams" from weaker models are worse than search. Leaderboard: Kimi's self-dreamed memory 4.4% vs none 6.7%. A writer of Qwen 27B's strength is in this regime.
- Error reproduction (2610.27406): persistent abstractions recreate errors. Procedural rules, such as "source X wins conflicts", are exactly the kind of abstraction that generalises wrongly. Gemini Argon's file-size rule never fired on new tasks.
- 2611.26361: weak models do better with *fewer* guidelines, so more notes can hurt.
- Frontier models gain nothing from wikis on top of logs (Hatchery), so the benefit may shrink as models improve.
- On the leaderboard (Kimi, low effort) search only equals no memory. Procedural guidance cannot help if the agent does not spend effort searching. Test-time compute is a confounder.

**Net:** Plausible and worth one clean experiment. Present it as a *targeted* combination: small, provenance-linked procedural notes that must be verified by search. Do not frame it as "use both." Also present (out of scope here) a pre-registered null: procedural notes help in-task misses but not out-of-task misses, because coverage of the writer, not strategy, caused the out-of-task loss.

---

## (D) Proposed experiment on FrontierMemory

Keep the strict setup: local Qwen 27B as both writer and agent, Hermes harness, the same 750 trajectories, same effort. Use 3 seeds × 15 tasks per arm, and score every arm on the same 742-check requirement grid.

**Arms**

| Arm | Content |
|---|---|
| A0 | No memory |
| A1 | Search only (FTS5 + read-only SQL) |
| A2 | Full dream notes (existing /learn) |
| A3 | Full notes + search (existing) |
| **A4** | **Procedural-only dream.** The writer is told to output only where to look, query templates, which source wins and why, conventions, and failure patterns. Each rule must cite trajectory IDs. Literal values, answers and file contents are banned, and a leakage linter checks this. |
| **A5** | **A4 + search**, with an instruction to verify any rule by search before relying on it. |
| A6 | Upper bound: human-written strategy card + search. This separates "the procedural idea works" from "the writer can't write it." |
| A7 (optional) | Notes-as-index: A4 plus pointers to the relevant trajectories (Hatchery L1 / TierMem). |
| A8 (optional) | Anti-persistence control: procedural guidance regenerated per task from search and then discarded (2610.27406). |

Equal-compute controls:
- Report dream tokens and GPU-hours against task tokens per arm.
- Add a matched-budget arm: search with extra test-time turns equal to the dream budget amortised per task. This answers "dreaming compute versus inference compute" directly.

**Measures**
- Primary: requirement-level pass rate, paired by check across arms. Use a mixed-effects logistic model with task random effects and task-cluster bootstrap CIs. Pass@45 is too underpowered for 2–4 pass differences.
- In-task versus out-of-task misses, using the existing taxonomy and coder, blind to arm. Split further into search-miss, conflict-choice, unstated-spec and evidence-not-seen.
- Search-behaviour metrics:
  - number of queries
  - recall of the evidence trajectories / files known to hold the answer
  - turns to first relevant hit
  - share of queries that follow a note's template
  - conflict-resolution accuracy on conflicting-source checks
- Bad-dream steering: count the cases where a note pointed to a wrong source or rule and the agent followed it and failed, against cases where search overrode it. Also report per-rule accuracy for each procedural rule.
- Leakage audit: fraction of A4 notes containing task values.
- Note length / context tokens (context-rot covariate).

**Hypotheses to pre-register**
- H1: A5 > A1 on in-task misses.
- H2: A5 ≥ A3 overall and fewer bad-dream failures.
- H3: A5 does not reduce out-of-task misses unless the writer has evidence coverage (compare A6).
- H4: the A4−A2 gap is largest where conflicting sources occur.

**Power:** With n=45 per arm and base rates around 15–20%, only differences of about 20 points or more reach significance. Rely on the 742 paired requirement checks, and say so in the write-up.

---

## (E) Open questions

1. Letta's actual numbers by reasoning level and memory model are unverified, because the post is unreadable from here. Ask for or fetch the text; it decides whether "bad dreams" applies to procedural-only notes.
2. Does the effect hold at higher task effort? The leaderboard (low effort) and Hatchery Part 2 (max effort) disagree on what search is worth.
3. Can a 27B writer produce correct procedural rules at all, or does it need a stronger writer? That would break the strict local-model rule, so treat it as a separate exploratory arm.
4. How many rules are best? 2611.26361 suggests a small selected subset for weak models.
5. Should procedural memory be updated online (ReasoningBank / ACE) or only offline? And should rules expire, as in Anti-Persistence?
6. Rules that encode retrieval *algorithms* (Hatchery Part 2's "remember how to remember", R²-Mem) versus natural-language tips: which survives transfer?
7. Out-of-task misses caused by the writer never seeing the evidence are a coverage problem. Better selection of which trajectories the writer reads, or search, may matter more than note type.

**Omission check:** I added the 2026 work I found: Anthropic dreaming and memory components, Auto-Dreamer, R²-Mem, APEx, TierMem, error reproduction, OEP, LongMemEval-V2, Evo-Memory and AmpUp. Not covered, for lack of time: Supermemory, Mastra and Hindsight product internals; Memory-R1 / MEM1 (RL memory managers, arXiv 2508.19828, 2506.15841); Training-Free GRPO (2510.08191); Agent KB (2507.06229).
