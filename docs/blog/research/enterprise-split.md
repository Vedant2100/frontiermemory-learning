<!-- Compiled by a research agent on 2026-12-26 from public web sources. Corrections from the independent check are in verification.md and override this file where they disagree. -->

# How enterprises split agent compute between offline memory building ("dreaming") and test-time compute: research report (2026-12-26)

**Main finding:** I found no public source that reports an enterprise's spend split between offline memory building and online inference, for any use case. Vendors price per seat, per outcome or per token, and memory work is folded into those prices. What does exist is per-task cost data, token-mix data and a handful of research cost models. "VC" marks a vendor claim and "Est" marks an estimate. Everything else is measured or comes from official docs.

## 1. By use case

| Use case | Tokens per task | Cost per task | Memory approach in use | Offline vs online split | Sources |
|---|---|---|---|---|---|
| **Coding: Claude Code** | Docs example session: 1.2k input, 5.3k output, 940k cache read, 50k cache write (about 94% cache reads). Agent teams use about 7x the tokens of a normal session. | About $13 per developer per active day and $150–250 per month. 90% of users stay under $30 per day (enterprise average). The earlier figure was $6 per day. | CLAUDE.md and MEMORY.md are injected at session start; only the first 200 lines or 25 KB of MEMORY.md load. Skills load on demand. Auto-compaction runs online. "Auto dream" (/dream) consolidates in the background. | Not published. Docs list "background token usage" (session recap, idle compaction) without giving a share. Auto-dream triggers (24 h and 5 sessions) come from blogs only. | code.claude.com/docs/en/costs (fetched 2026-12-26); components-of-agent-memory (2026-11-06); dev.to/finisky auto-dream posts (Mar 2026, unverified) |
| **Coding: Codex** | Token-billed since 2026-04-02 | A "typical task" uses 5–45 credits (GPT-5.5) or 5–40 credits (GPT-5.6-Sol) (VC rate card). The dollar value of a credit depends on the plan. | AGENTS.md, plus memory features | None | help.openai.com/articles/20001106-codex-rate-card |
| **Coding: Devin** | n/a | $2.25 per ACU, about 15 minutes of work per ACU (VC). Per-task estimates from third parties range from 0.25 to 60 ACU and conflict. | Knowledge entries and playbooks (procedural) | None | docs.devin.ai/billing |
| **Coding: GitHub Copilot agent** | n/a | One premium request per session times a model multiplier (changelog 2025-07-10). Moving to "AI Credits" (changelog 2026-04-27). | Repo instructions files | None | github.blog/changelog/2025-07-10…; …/2026/04/27… |
| **Coding: Cursor** | No public number found | No public number found | Rules and memories | None | (gap) |
| **Customer service** | Est: 600 input and 400 output tokens for a simple exchange (ibl.ai). Est: about 6 calls × 6k input per reply, roughly 40k input and 2.6k output (myaskai). | Fin $0.99 per resolution ($1.99 voice) (VC). Agentforce $2 per conversation or $0.10 per action in Flex Credits (VC). HubSpot $0.50 per conversation. Sierra about $1.50 per resolution (Sacra, unconfirmed). Decagon prices per conversation or per resolution (rate not public). Human handling is about $10–15 per ticket (Sacra). | Mostly procedural, authored by humans offline: Decagon AOPs, Fin Guidance and Procedures with simulations. Retrieval over the knowledge base happens online. User memory is arriving (Decagon Spring 2026; Sierra Context Engine). | None. ibl.ai claims price is 50–200x token cost (Est, interested party). | intercom.com/learning-center/ai-customer-service-agent-pricing-comparison; salesforce.com/agentforce/pricing; stripe.com/customers/intercom-pricing; sacra.com; ibl.ai/blog/what-ai-customer-support-actually-costs-2026 |
| **Security / SOC** | Measured (Elastic, 36,822 conversations, about 8B tokens, Sonnet 4.5): about 113k tokens per alert with specialized agents vs about 649k for a single agent with skills. About 36k input tokens per LLM call. | Specialized agents $0.69–1.48 vs single agent $3.42–3.82 per investigation. Marketed prices are $9–10 per alert (D3, VC). | Methodology written inline in the prompt (procedural) beat skills loaded at runtime: 43k vs 347k tokens, and 4 of 4 vs 2 of 4 traced (n=4, directional). | None. This is the clearest evidence that baking procedure in offline cuts online tokens 3–8x. | elastic.co/security-labs/agentic-soc-token-budget-architecture (2026-07-24); d3security.com/resources/agentic-soc-cost-per-alert |
| **Data / analytics** | About 4,428 schema tokens per query for 28 tables (Strategy, VC). Text-to-SQL without a semantic layer: 13–17 turns. | Semantic layer about $0.02 per answer vs up to $0.20 for other interfaces (Haiku, Fivetran, Sep 2026, VC). | Semantic layer or dbt models are curated offline semantic memory. Raw-schema search happens online. | Not stated. The pattern is "build the layer once, query cheaply." | fivetran.com/blog/what-a-dbt-project-is-worth-to-an-agent; docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026; neo4j.com/blog/…cut-text2sql-token-costs… |
| **Eval generation / testing** | Agent benchmarks: 30–200k tokens per task. Knowledge questions: 1–5k (Est). | One anecdote: $0.0007 vs $0.0137 per accepted synthetic question. An LLM judge can cost more than the agent it grades. | No published memory pattern | None | arize.com/resources/llm-evaluation-costs; benchmarkingagents.com/cost-per-eval |
| **Enterprise ops, back office, sales** | No public token or cost data found | Agentforce per-action pricing is the only rate card | Mostly CRM records plus procedures | None | (gap) |

**Market context.** Menlo Ventures (2026-11-03) puts enterprise AI spend at $177B. Coding is $34.0B and chatbots $25.0B, together 76% of the $77.3B application market (menlovc.com/perspective/2026-the-state-of-enterprise-ai; Menlo is an Anthropic investor). In Menlo's 2025 report, support and success was about 9% of departmental spend (about $630M), against $4.0B for coding. Gartner (2026-09-16) forecasts $2.7T in total AI spend for 2026, with agent and assistant spend up 77.3%. Neither firm reports memory vs inference spend.

**Token mix: OpenRouter State of AI 2026** (openrouter.ai/state-of-ai/2026, data through 2026-11-30, measured):
- Agentic keys sent 79% of tokens in November.
- Input-to-output ratio for agentic traffic rose from 61 to 94 over 2026. Across all paid traffic it went from 11.5 to 45.7, and for human keys it stayed near 8.
- The average agentic request carried 86.2k tokens, about 24x the human average.
- Agentic conversations averaged 112 turns. 80% of agentic requests used a tool.
- Cache reads rose from 55% to 91% of agentic input tokens.
- Reasoning was 59% of agentic output tokens.
- Software implementation was 18% of classified tokens.

Manus reported about a 100:1 input-to-output ratio and called KV-cache hit rate its top metric (2025-07-18). Anthropic reported that token usage alone explains 80% of performance variance in its multi-agent Research system (anthropic.com/engineering/multi-agent-research-system, 2025-06).

What this means: the online bill is dominated by reading context, mostly from cache, not by reasoning. Reasoning is about 59% of agentic output, but output is only about 1% of tokens. Memory systems therefore earn their keep by shrinking or redirecting what the agent reads.

**Memory product pricing:**
- Anthropic Dreams (Managed Agents, research preview): billed at standard token rates. Takes 1–100 sessions per dream. Cost "scales roughly linearly" with the number and length of sessions. Runs take minutes to hours. The input store is never modified (platform.claude.com/docs/en/managed-agents/dreams).
- Anthropic memory tool and context editing (2025-09-29): memory plus context editing gave +39% on an internal agentic-search eval. Context editing alone cut tokens by 84% in a 100-turn eval (anthropic.com/news/context-management).
- OpenAI Dreaming V3 (June 2026): about 5x less compute to serve, per secondary press (Digital Trends). OpenAI itself gives no numbers (openai.com/index/chatgpt-memory-dreaming).
- Mem0: dropped to Free and Custom plans only on 2026-10-26.
- Zep: charges per write ("episode" credits); reads are unlimited.
- Supermemory: Free to $399 per month.
- AWS AgentCore short-term memory: moved to per-GB pricing (2026-10-12).
- Letta: reportedly sunset its server-side sleep-time agents on 2026-03-16 (agentsindex.ai, unverified).

All of the vendor memory prices above are VC, third-party aggregators, and in flux.

## 2. Offline-to-online compute ratios: what the literature gives

1. **Sleep-time Compute (Letta/UC Berkeley, arXiv 2504.13171, 2025-04-17).**
   - About 5x less test-time compute for the same accuracy on Stateful GSM-Symbolic and AIME.
   - Up to 2.5x lower cost per query when sleep-time work is amortized over 10 queries per context.
   - The cost model weights test-time tokens 10x (t=10), because latency-optimized inference is more expensive.
   - The gain depends on how predictable queries are from the context. This is the only explicit amortization model I found.
2. **LightMem (arXiv 2510.18866, ICLR 2026).**
   - Online-only savings: up to 106–117x fewer tokens.
   - Total savings including offline "sleep" updates: only 21.8–38x.
   - So once consolidation is in place, the offline step accounts for most of what remains. This is my inference, and it assumes baseline cost is mostly online.
3. **Anthropic, "Components of agent memory" (2026-11-06).**
   - Wiki plus search met 61% of graded criteria, search alone 53%, wiki alone 48%.
   - Wiki plus search saved about 20k tokens per question.
   - The wiki-alone score rose from 13% to 48% as dreaming scaled from 2 to 128 sessions over a corpus of about 420M tokens.
   - The essay warns that checking all memories continuously "might not be practical" and recommends tuning dreaming cadence to how volatile and how often accessed the memories are.
4. **Hatchery, "The bitter lesson for agent memory" (2026-12-02, VC).**
   - On DolphinBench, raw log plus search scored 85.7% for $4.73 with $0 ingest. Graphon scored 84.0% for $11.84; Mem0 scored 70.7% for $96.21.
   - Raw logs cost about 8–10x less than in-context for the same history.
   - Dreamed wikis add accuracy for smaller models: +0.227 for Sonnet 5.5, +0.134 for Haiku 5.5, +0.118 for GPT-6 Luna. They add about 0 or slightly negative for Opus 5.5, GPT-6.1 Terra and GPT-6.1 Sol.
5. **Mem0 paper (arXiv 2504.19413).** More than 90% token savings vs full context, but this excludes extraction cost. A third party estimates $0.30–0.80 per 100-turn conversation for memory management (unverified).
6. **ACE (arXiv 2510.04618, ICLR 2026).**
   - Offline playbook building needed 75.1% fewer rollouts than GEPA.
   - Online adaptation cost 83.6% less in tokens than Dynamic Cheatsheet.
   - Accuracy gains: +10.6% on agents, +8.6% on finance.
7. **ReasoningBank plus MaTTS (arXiv 2509.25140, Google).** This is the one published design where memory and test-time scaling are tuned to each other: scaled rollouts feed memory curation. It reports +3 points success and 0.4 fewer steps on WebArena over memory alone.
8. **Risk of bad consolidation: "Useful Memories Become Faulty…" (arXiv 2605.12978, 2026-05).**
   - Utility rises and then falls below the no-memory baseline (ScienceWorld after about 20 updates; WebShop drops from 0.64 to 0.20).
   - Keeping raw episodes recovers most of the lost gain. The authors recommend gating consolidation.
   - Related results: "Do Agent Optimizers Compound?" (arXiv 2607.14004) finds GEPA-optimized agents do worse than baseline on new tasks unless regression control is built in. Arize's write-up "Two labs started dreaming" recommends writing to a new store and evaluating it before promotion.

## 3. Gaps where no public data exists

- No enterprise or vendor publishes its offline-memory vs online-inference spend, in any use case.
- No per-task token numbers for Cursor, Zendesk, Sierra, Decagon, sales agents or back-office agents.
- No dollar cost for a dream at production scale. Anthropic gives only "linear in sessions," and the 128-session wiki run reports no cost.
- No cross-use-case study of memory type (procedural, semantic, episodic) against cost.
- Analyst reports (Menlo, Gartner, the Anthropic Economic Index) stop at department or market dollars. The Economic Index found capability matters more than cost in deployment decisions (January 2026 report).
- Not checked in this pass: a16z, McKinsey, IDC, Ramp and Brex spend data, Google memory features. A quick check found nothing obviously decisive, but this was not exhaustive.

## 4. Takeaways for recommending memory by use case

1. **Spend offline compute where the same procedure repeats and queries are predictable.** Support (AOPs, Fin Procedures), SOC (Elastic's inline methodology: 3–8x fewer tokens, better traces) and analytics (semantic layer: about 10x cheaper and more accurate) all already pay offline for procedural or semantic structure. This matches the sleep-time paper's predictability condition: the more queries per context, the better the amortization.
2. **Model tier changes the answer.** Consolidated wikis help small and mid models a lot (+0.12 to +0.23 reward) and help frontier models little or not at all. Both Hatchery and Anthropic report that frontier models do better when left to judge salience. For cheap-model, high-volume deployments (support, triage), budget for dreaming. For frontier-model coding agents, invest in raw-log search and keep injected memory small.
3. **Never replace raw logs. Layer consolidated memory on top of search.** The best configurations keep search underneath: Anthropic's wiki plus search at 61%, the episodic-only control in arXiv 2605.12978, and Hatchery. Unchecked consolidation degrades over time. Gate every dream behind an eval and write to a new store. This supports the hypothesis that consolidated procedural memory improves search strategy, and it also says how to make that safe.
4. **Size the offline budget to the online bill it removes.** Online agent cost is mostly cached context reads (91% cache, input-to-output ratio about 94:1). A rough rule: dream only while (queries per context) × (tokens saved per query) × (online price, including any latency premium) exceeds the dream's cost. Sleep-time compute breaks even at a few queries per context. LightMem's numbers show the offline step can become most of the remaining cost. My estimate of where this lands, with no published support: in high-volume support or SOC, a few percent of total tokens on offline work, triggered by volume. In coding, offline spend triggered by sessions, as auto-dream does after 24 h and 5 sessions.
5. **Eval generation has no public baseline.** Treat it as procedural memory: generation recipes, rubric pitfalls and judge calibration notes distilled offline, with search over past failing cases online. Measure cost per accepted test case, because no published benchmark exists. This is a place where we could publish original numbers.

## Self-review

Use cases with no numbers (Cursor, Zendesk, sales, back-office ops) are marked as gaps rather than guessed. Several model names (GPT-6.x, Fable 5, Opus 5.5) are as the sources state them. Numbers from Hatchery, Letta, Intercom and Menlo are vendor or interested-party claims. The OpenAI 5x compute figure and the Claude Code auto-dream triggers come from secondary sources.
