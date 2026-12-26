<!-- Independent check, 2026-12-26: each load-bearing claim in the other three files read against its source. Where this file disagrees with them, this file wins. -->

# Independent check of enterprise-split.md, hybrid-hypothesis.md and compfly-blogs.md (2026-12-26)

I read all three reports in full and then read the public sources myself. Most of the load-bearing numbers hold up. Six things do not:
- **Letta's Dec 2026 post:** its numbers remain unverified.
- **ReasoningBank figure:** the hybrid report has it wrong.
- **LightMem range:** the enterprise report has it slightly wrong.
- **Hatchery "dispute":** compfly-blogs.md says a competitor called Hatchery's setup misconfigured. The cited page does not say that.
- **Claude Code "auto-dream":** it is not in the official docs.
- **One WebShop number:** it is mis-described.

Sites that refused access or failed: letta.com returned 403 to earlier agents, so I did not retry it. thenewstack.io did not resolve (DNS failure). The AWS episodic-memory blog body was truncated.

## 1. Verification table

| Claim | Source | Status | Correct value / note |
|---|---|---|---|
| Hatchery Part 1: CL-Bench wiki deltas Opus −0.011, Terra −0.004, Sol +0.039, Luna +0.118, Sonnet 5.5 +0.227, Haiku 5.5 +0.134 | hatchery.build/blog/the-bitter-lesson-for-agent-memory (A. Kumar, 2 Dec 2026) | Confirmed | 5 runs each, except Sonnet raw-logs (3). Stateless baselines exist too, e.g. Opus 0.422. |
| DolphinBench: raw logs 85.7% $4.73, Graphon 84.0% $11.84, Mem0 70.7% $96.21, Supermemory 83.0%, Hindsight 69.5%, Honcho 68.5%, built-in 65.7% | same | Confirmed | Costs are whole-run costs. Graphon and Supermemory are self-reported. The other costs: Supermemory $71.18, Honcho $142.85, Hindsight $84.65, built-in $61.48. |
| Raw logs cost "~8–10x" less than 500K in-context | same | Mostly confirmed | Luna 9.6x and Sol 8.5x, but Terra 7.5x. The post's own phrase is "roughly a tenth". |
| LongMemEval V1-S 94.6, V1-M 92.2, V2 79.8 (AgentRunbook-C 81.2) | same | Confirmed | |
| Hatchery Part 2 exists and runs on FrontierMemory | hatchery.build/blog/generating-retrieval-algorithms-at-test-time (23 Dec 2026) | Confirmed | Uses Letta's FrontierMemory: 15 tasks, 800 transcripts (~46.5M tokens), 48,105 events, 3 runs × 15 tasks, max effort. |
| Vanilla→RLM: Hydrogen 55.6→64.4, Opus 5.5 55.6→71.1, Neon 68.9→75.6; cost about equal; 20–40% fewer root-context tokens | same | Confirmed | Cost per task: Opus $7.71→$7.70, Neon $2.67→$2.60, Hydrogen $0.80→$0.81. |
| Part 2 leaves "remember how to remember" open | same | Confirmed | It closes: "What would be possible if models discovered algorithms at test time, saved and improved them across tasks?" |
| Anthropic: wiki+search 61%, search 53%, wiki 48% | anthropic.com/engineering/components-of-agent-memory (6 Nov 2026) | Confirmed | 25 Stainless questions. The text says the aggregate "rose from 54% to 61%". |
| About 20K tokens saved per question | same | Confirmed | |
| Wiki-alone score 13%→48% over 2–128 sessions | same | Confirmed, with a caveat | The text says "over 128 sessions" and "from two sessions to 128", but the chart's x-axis is 2M–128M dreaming tokens. Say "as dreaming scaled up" and don't mix sessions and tokens. Corpus is about 420M tokens. Harvey merger result: wiki 87% vs search 73%. |
| "Might not be practical" quote and advice to tune dreaming cadence | same | Confirmed | |
| FrontierMemory v1.2 (Kimi K3.1 Pro, low effort): search only 6.7% = no memory 6.7%; gold memory 91.1% | frontiermemory.com | Confirmed | 45 trials per row. |
| Kimi self-dream 4.4% | same | Confirmed | Dream cost $43.29. Muse Ember also scores 4.4%. |
| "Opus dream 77.8% at $249" | same | Confirmed if it says Opus **5.6** | $249.25. Opus 5.5 scores 53.3% at $84.59. Fable 5.2 scores 75.6% at $325.22. Gemini 4 Neon scores 57.8% at $28.70. |
| OpenRouter: cache reads 91%, input:output 94:1, reasoning 59% | openrouter.ai/state-of-ai/2026 | Confirmed | Cache reads went 55%→91% (Dec 2025→Nov 2026). Agentic input:output went 61→94. Reasoning is 59% of agentic *output* (October). Also confirmed: 79% agentic share, 86.2K tokens per request, 112 turns, 80% tool use. |
| Elastic: ~113K vs ~649K tokens per alert; $0.69–1.48 vs $3.42–3.82; 43K vs 347K tokens; 4/4 vs 2/4 traced | elastic.co/security-labs/agentic-soc-token-budget-architecture (24 Jul 2026) | Confirmed | Exact: 43,333 vs 346,767 tokens. Based on 36,822 conversations, ~8B tokens, ~99.3% Sonnet 4.5. The matched test is n=4 with one run each. |
| Sleep-time compute: ~5x less test-time compute; 2.5x lower cost per query; t=10; 10 queries per context | arXiv 2504.13171 | Confirmed | The paper says "**up to** 2.5×" at 10 queries per context, with t=10. Accuracy gains are up to 13% (GSM) and 18% (AIME). Gains correlate with how predictable the query is. |
| 2605.12978: utility rises then falls below no-memory; ScienceWorld ~20 updates; WebShop 0.64→0.20; raw episodes help | arXiv 2605.12978 ("Useful Memories Become Faulty…") | Partly wrong | ScienceWorld peaks near step 20 and falls "sometimes below" the no-memory baseline. WebShop 0.64→0.20 is AWM across **memory size** (8→128 examples), not across updates. 0.20 **equals** the no-memory baseline; it does not fall below it. Episodic-only stays competitive. Also: GPT-5.4 fails 54% of ARC-AGI problems it had previously solved. |
| 2610.27406: errors regenerate through abstraction; anti-persistence | arXiv 2610.27406 (19 Oct 2026) | Confirmed, with a nuance | The paper says "higher overall held-out success and the lowest average LLM-call cost among the evaluated designs". It does not say best in an absolute sense. |
| 2611.26361: 39.9% → 51.2% (all 199 guidelines) → 55.4% (~29 selected) | arXiv 2611.26361 (19 Nov 2026) | Confirmed | 55.4% is the mean of two runs. The quote "property of the model, not the memory" is exact. |
| R²-Mem: +22.6% F1, −12.9% tokens, −20.2% search iterations | arXiv 2605.13486 | Confirmed | Only the F1 figure carries "up to". The method distils offline and guides search online. |
| APEx: +3.0 over the best memory baseline across 7 benchmarks | arXiv 2609.02253 | Confirmed | Also +14.7 over GPT-5.4. Unclear whether +3.0 is an average. |
| Auto-Dreamer: GRPO, +7 on ScienceWorld, 12x smaller bank, transfers | arXiv 2605.20616 | Confirmed | |
| CompFly AgentDojo post | compfly.ai/resources/blog/agentdojo (21 Sep 2026) | Confirmed | ASR 30.8%→0.3%. Slack benign utility 76.2→57.1. Slack under attack 51.4→12.4. Workspace under attack 40.7→10.7. FPR 3.8% (per benign tool response). 949 attacked pairs, 97 benign tasks. |
| Letta "Is trajectory search all you need…" (Dec 2026) | Letta research index and X post of 4 Dec (title only); the quote appears only in a search-engine summary | Could not verify | The title and date exist. The "dreaming significantly beats trajectory search, but trajectory search beats 'bad dreams' from weaker models" quote appears only in a search-engine summary of the post. **No public secondary source gives any numbers.** softtechhub.us (26 Dec) repeats only the 6.7/6.7/91.1 leaderboard baselines. |
| ReasoningBank "WebArena 17.1→24.1 (AWM 21.4)" (hybrid report) | arXiv 2509.25140, Table 1 | Wrong | WebArena overall with Gemini-2.5-flash: no memory 40.5, AWM 44.1, ReasoningBank 48.8, +MaTTS 51.8 (steps 9.7→7.9). The enterprise report's "+3 points, −0.4 steps from MaTTS" is correct for flash only. Pro: +2.4/−0.3; Claude 3.7: +2.5/−0.1. Introduction: "up to 20% relative, 16% fewer steps". |
| LightMem: online 106–117x; total 21.8–38x | arXiv 2510.18866 | Slightly wrong | Total is **38x (LongMemEval) / 20.9x (LoCoMo)**. Online-only is 106x/117x. |
| ACE: +10.6% agents, +8.6% finance; 75.1% fewer rollouts; 83.6% lower cost | arXiv 2510.04618 | Partly verified | The +10.6 and +8.6 are in the abstract. The 75.1% and 83.6% are **not** in the abstract; I did not check the body. |
| Anthropic context management: +39%, 84% fewer tokens | claude.com/blog/context-management (29 Sep 2025) | Confirmed | Context editing alone gives +29%. |
| OpenAI Dreaming: ~5x less compute | openai.com/index/chatgpt-memory-dreaming (4 Jun 2026) | Confirmed, so the report's "OpenAI gives no numbers" is **wrong** | OpenAI's own page says "approximately 5x" less compute to serve dreaming **to Free users**. |
| Anthropic Dreams API: billed at token rates, 1–100 sessions, cost roughly linear, input store never modified | platform.claude.com/docs/en/managed-agents/dreams | Confirmed | It is a research preview. Runs take "minutes to a few hours". |
| Claude Code: $13 per active day, $150–250 per month, 90% under $30; ~7x for agent teams; MEMORY.md 200 lines / 25KB | code.claude.com/docs/en/costs, /memory | Confirmed | The 7x applies "when teammates run in plan mode". **No "auto dream" or /dream appears in the official docs.** The 24 h / 5-session triggers are from blogs only and unverified. The "$6/day earlier" figure was not checked. |
| Menlo: $177B; coding $34.0B; chatbots $25.0B; apps $77.3B | menlovc.com (3 Nov 2026) | Confirmed | 2026 customer support/success is **$2.7B**. The report cited the 2025 ~$630M figure. No memory or inference split is given. |
| "Competitor said Hatchery's setup was misconfigured" (compfly report) | ai-tldr.dev page cited | Not supported | The page describes no dispute. The real public rebuttal is AmpUp's "Search Is Not Learning" (11 Dec 2026), whose numbers are confirmed: ALFWorld 79.1 / 82.8 (BM25) / 97.8 (notes); CRMArena-Pro 57.6→76.7, with Haiku 5.5 and notes written by a stronger model. |
| 2607.14004: GEPA does worse than baseline on new tasks | arXiv 2607.14004 | Confirmed, with a nuance | GEPA "transfers below the unoptimized baseline" on new tasks, but its lifelong average is 66.0 vs 58.7 for baseline. This is a RELAI technical report, and RELAI is an interested party. |
| Fin $0.99 per resolution | intercom.com pricing (via search) | Confirmed, with a nuance | Fin charges $0.99 per **outcome**: a resolution, a procedure handoff or a disqualification. Voice is $1.99. Secondary sources report that Salesforce acquired Fin/Intercom in 2026 (unverified). |

**Internal consistency flag:** the hybrid report says "the same 750 trajectories", but Hatchery describes FrontierMemory as 800 transcripts (~46.5M tokens). Check which corpus slice our arms use before publishing.

## 2. Gaps and fills

**(a) Enterprise split and recommending memory by use case**
- **What's still missing:** no public source gives an offline-memory vs inference spend split. This still holds after my extra searches. a16z's CIO survey (Jan 2026; secondary reports say LLM spend is about $7M per enterprise), Mayfield (91% increasing agent spend), Futurum and BCG report only totals. No McKinsey number turned up. A blog should say plainly that no published split exists.
- **Vendor recommending memory type by use case (missing from the reports):** AWS Bedrock AgentCore has four built-in strategies:
  - semantic, for facts
  - user-preference, for personalisation
  - summary, for session continuity (a guide suggests 30–60 day expiry)
  - episodic with cross-episode reflections, for learning from task outcomes

  The AWS Well-Architected Agentic AI Lens (agentperf03-bp01) recommends keeping these separate so the agent queries only the record type it needs at each step. This is the closest public "memory type by use case" guidance (docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-configuring-built-in-strategies.html).
- **Cursor:** the gap can now be filled. Cursor's native Memories (beta, June 2025) were reportedly removed in v2.1 (Nov 2025). Cursor now relies on human-written rules and AGENTS.md, and third-party plugins (Supermemory, Hindsight) add memory. This is from forum and secondary sources, so check the changelog.
- **Model-tier evidence for recommendations:** Hatchery CL-Bench (wikis help weaker models), 2611.26361 (fewer guidelines work better for a 120B model), AmpUp (notes written by a strong model, used by Haiku: +15–19 points), and the leaderboard (dreamer quality ranges from 4.4% to 77.8%). Together these support recommending a strong dreamer and a cheap executor. That is a cost-model lever the reports do not state outright.

**(b) Novelty of "procedural dreaming steers search"**

The reports cover most of the literature, but I found several more close neighbours:
- **WikiTrace** (arXiv 2611.14320, Nov 2026): insights linked to their source trajectories, which the agent descends with tools when an insight is vague, conflicting or came from a failed run. It reduces "memory-induced degradation" (no numbers in the abstract). This is **very close** to proposed arms A5 and A7 and must be cited.
- **ReMe** (2512.10696): a procedural experience pool. Its authors name single-shot retrieval as a limitation.
- **REM** (2610.27377): when to retrieve and what to forget, for coding agents.
- **"Managing Procedural Memory in LLM Agents"** (2606.23127).
- **MEM1** (2506.15841): RL-learned compact state, 3.5x performance and 3.7x less memory vs Qwen2.5-14B.
- **Memory-R1** (2508.19828): RL memory manager trained on 152 QA pairs.
- **Agent KB** (2507.06229 v5): GAIA pass@3 55.2→73.9, SWE-bench Lite 24.3→28.3. Numbers vary across versions.
- **Training-Free GRPO** (2510.08191): natural-language "semantic advantage" experience as a token prior. The $18 cost figure was not found.

What is still open: restricting the dream to procedural/search-strategy content, measured separately on in-task vs out-of-task misses. That remains unpublished as far as I can find. The framing has to distinguish itself from R²-Mem, APEx and WikiTrace, and Hatchery Part 2 explicitly poses it as an open question.

**(c) Blog for enterprise readers**

What the plan is missing:
- **A cost model in dollars per accepted outcome.** Fin bills per outcome, and Anthropic's Dreams cost scales roughly linearly with sessions.
- **Governance points enterprise buyers ask about:**
  - Dreams are not eligible for ZDR or HIPAA.
  - Write to a new store and review it before use, as Anthropic's API does by design.
  - Memory poisoning (OEP 2605.18930, AgentPoison, MINJA), which fits CompFly's security brand.
- **Low-effort vs max-effort contrast on the same benchmark:** search-only scores 6.7% at low effort with Kimi (leaderboard) but 55.6–68.9% at max effort with frontier models (Hatchery Part 2). This is the clearest public evidence for "test-time compute vs dreaming". These are different models, so present it as illustrative, not causal.

## 3. Claims the blog must NOT make

1. **Any number from Letta's Dec 2026 post.** Also do not present the "bad dreams" quote as verified; attribute it to a summary of the post, or leave it out.
2. **"Enterprises spend X% on memory vs inference".** No source exists.
3. **"A competitor showed Hatchery was misconfigured".** Unsupported. Cite AmpUp's reply instead.
4. **"ReasoningBank lifts WebArena 17.1→24.1".** Wrong; use 40.5→48.8 (Gemini-2.5-flash).
5. **"LightMem total savings 21.8–38x".** Wrong; it is 20.9–38x.
6. **"WebShop drops from 0.64 to 0.20 below the no-memory baseline after updates".** Wrong axis: it is across memory size, and 0.20 equals no-memory.
7. **"OpenAI gives no numbers".** Wrong. OpenAI states "approximately 5x" less compute, for Free users only.
8. **Claude Code auto-dream triggers (24 h / 5 sessions) or a "/dream" command as official.** Unverified.
9. **The ACE 75.1% / 83.6% figures**, unless checked in the paper body. The "$6/day" figure and Sierra's $1.50 are also unverified.
10. **"Raw logs are 8–10x cheaper"** as a universal figure. Terra is 7.5x; say "roughly a tenth" and attribute it to Hatchery.
11. **"13%→48% over 2→128 sessions"** stated as sessions alone. Anthropic's chart uses dreaming tokens (2M–128M).
12. **"Opus dreams 77.8%"** without the version. It is Opus 5.6; Opus 5.5 scores 53.3%.
13. **Low-effort leaderboard vs max-effort Hatchery Part 2 as a controlled comparison.** The models and effort levels both differ.
14. **"Agent teams use 7x tokens"** without the plan-mode qualifier.
15. **"Nobody combines consolidated memory with search".** False (Anthropic, ExpeL, WikiTrace, APEx, R²-Mem). Only the procedural-only, in-task vs out-of-task framing is new.
