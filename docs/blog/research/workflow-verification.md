<!-- Independent check of workflow-taxonomy.md and workflow-evidence.md against primary sources, 2026-12-29. Overrides both where they disagree. -->

## Fact-check of workflow-evidence.md and workflow-taxonomy.md (opened primary sources, 2026-12-28)

I opened every source myself: arXiv HTML pages, the arXiv API "comments" field for venues, and the vendor pages. I ran a raw curl of the think-tool page to settle the table vs text question. No site refused access. github.blog returns a 301 to blog.github.com, and I fetched the new URL. I edited no files.

**Bottom line:** Almost every number holds. Seven things are wrong: the SOC Self-Consistency claim, two quotes, the CRMArena note-writer, two venue tags, and the think-tool airline numbers. The bigger risks are in framing, listed after the table.

### Verification table

| # | Claim | Report says | Source says | Status | Fix |
|---|---|---|---|---|---|
| 1 | ReasoningBank WebArena SR | flash 40.5→48.8, pro 46.7→53.9, Claude-3.7 41.7→46.3; steps 9.7→8.3 | Table 1, exactly these | confirmed | none |
| 1 | Synapse WebArena | 42.1 / 47.7 / 42.6 | same | confirmed | none |
| 1 | AWM inside ReasoningBank Table 1 | 44.1 / 47.6 / 40.8 | same | confirmed | none |
| 1 | SWE-bench Verified | flash 34.2→38.8 (30.3→27.5 steps), pro 54.0→57.4 (21.1→19.8); Synapse 35.4 / 53.4 | same. The column is labelled "AS" | confirmed | none |
| 1 | MaTTS k=5 | 51.8 / 56.3 / 48.8 | Table 1 "+MaTTS" overall, same | confirmed | none |
| 1 | Shopping, vanilla TTS vs MaTTS | 52.4 vs 55.1 | same, but **55.1 is Best-of-N**; pass@1 is 53.0. No-memory MaTTS 39.0–42.2 | confirmed, needs label | Label as BoN, or use 53.0 pass@1 |
| 1 | ReasoningBank venue | "ICLR-26 per prior notes" | arXiv comment: "Accepted to ICLR 2026" | confirmed | Cite as ICLR 2026 |
| 2 | Agent KB, SWE-bench Lite | OpenHands/Claude-3.7 30.0→46.7 at 50 iterations; 41.3 at 100 iterations without memory; SWE-agent/GPT-4.1 24.3→31.7 | same. **At 100 iterations with memory: 48.3** (gain +7.0). GPT-4.1 at 100: 27.0→35.3 | confirmed | Show the 100-iteration gain beside the 50 |
| 2 | Agent KB, GAIA | 55.2→61.2, 58.8→65.5, OWL 43.6→52.7; L3 30.8→23.1; raw workflow 58.18 vs 61.21 | same. L3 is flat for the smolagents runs (34.6, 38.5). The paper does not call the full row "experience units" | confirmed | none |
| 3 | AWM | WebArena 23.5→35.5, 5.9 steps, SteP 33.0; Mind2Web 36.2→45.1 offline / 43.6 online; cross-domain 35.5 vs 32.6; Synapse 30.6 vs AWM 34.6 (GPT-3.5) | same. **23.5 is BrowserGym from a different paper** (Drouin et al.), not an AWM ablation. The paper says both 7.9% and 7.6% for the gain over SteP; 7.6% is correct | confirmed | Write "vs prior best published method", not "no memory" |
| 4 | DAEDALUS, τ²-retail | 57.5/22.5 → ACE 70.5/37.5, ExpeL 67.0/37.5, DAEDALUS 67.5/37.5, ReasoningBank 64.0/32.5; costs $0.5–0.9, AutoGuide $3.2, ERL $5.1, ACE $2.2 | same | confirmed | none |
| 4 | DAEDALUS models | "GPT-5.4-mini solver, GPT-5.4-high writer" | Solver GPT-5.4-mini; auxiliary agents "GPT-5.4". I found no "high" | wrong (minor) | Write "GPT-5.4 writer" |
| 4 | DAEDALUS, AppWorld | 44.3 → ACE 60.5, ExpeL 59.0, DAEDALUS 60.2 | same. Also: ACE costs $7.6/run vs $3.2 for no memory | confirmed | none |
| 4 | AutomationBench Ops | 31.7 / ExpeL 42.6 / DAEDALUS 36.0 / ReasoningBank 19.1 / ACE 26.3; Luna solver, Terra writer | same (GPT-5.6 Luna and Terra) | confirmed | none |
| 4 | Memory build cost | $109.7, 90 sessions, AppWorld | same (Table 3, Gen. $) | confirmed | none |
| 4 | τ²-airline excluded | ground-truth errors | same (citing Rabanser et al. 2026). Telecom was also excluded | confirmed | none |
| 5 | MemComposer pass^1 | Qwen3-4B retail 45.6→53.7, airline 32.5→50.0; Ministral-8B 58.1→68.1, 17.5→38.8; learned 60.0/52.5/75.0/40.0 | same (v2, 24 Oct 2026) | confirmed | none |
| 6 | LightMem, LongMemEval-S, GPT-4o-mini | NaiveRAG 61.00, FullText 56.80, Mem0 53.61, LightMem 68.64, A-MEM 62.60, LangMem 37.20, MemoryOS 44.80 | same | confirmed | none |
| 6 | LightMem token savings | 38x, 20.92x LoCoMo, 106–117x online | abstract: up to 38x / 20.9x total and 106x / 117x online | confirmed | none |
| 6 | LightMem venue | tagged [arXiv] | arXiv comment: "ICLR 2026" | understated | Tag as ICLR 2026 |
| 7 | MUSE | 51.78 vs OpenHands-Versa/Claude-4 Sonnet 43.19; hard set 23.65→33.41; DeepSeek-V3 28.01→36.75 | same. **Hard set is 12 tasks; the DeepSeek transfer is an 18-task subset** | confirmed | State the n |
| 8 | EnterpriseOps-Gym, oracle plans | +14–35 pts; Kimi-K2 CSM 7.1→42.2; Qwen3-4B 3.8→37.2 | same (37.16). These are human-written plans, not memory | confirmed | none |
| 8 | EnterpriseOps-Gym, thinking budget (GPT-OSS-120B) | low CSM 1.1; Drive 8.6→41.0; Teams 4.0→32.0; ITSM 1.1→6.1 plateau; Email peaks at medium | same (Email peak is 45.2). The paper gives no medium values for most domains | confirmed | none |
| 8 | Top model | Opus 4.5, 37.4% | same | confirmed | none |
| 8 | Venue "ICML-26 per search listing" | — | No venue on the page and no arXiv comment | unverifiable | Tag as arXiv |
| 8 | No memory experiments | — | correct: memory is listed only as future work | confirmed | none |
| 9 | SOC 2612.08243, quote | "Greater computational effort does not correspond to better triage." | verbatim in abstract; 24,960 investigations; GPT-4.1, GPT-5.4, Haiku 5.5 | confirmed | none |
| 9 | Rank correlation | negative in 5 of 6 | "negative in five of the six pairs and reaches at most 0.3" | confirmed | Add "weak (at most 0.3)" |
| 9 | CoVe; 86% | 7–15x tokens, last or second to last; 86% | same | confirmed | none |
| 9 | Self-Consistency | "best in 4 of 6 pairs" | "has the higher F1 score [than Direct-Prompt] in four of the six pairs". Highest F1 in only **2 of 6** (wardbeck GPT-4.1, wardbeck Haiku). Leaders are often statistically tied | **wrong** | "Beats Direct-Prompt in 4 of 6; top in 2 of 6" |
| 10 | AmpUp ORCA-bench (Dec 11 2026, Haiku 5.5, 253 incidents) | 35.2 vs 7.9 vs 6.3 (docs 9.1); wrong-only 28.5→7.1; $0.0242 vs $0.0329 | same. Notes were learned from 454 graded runs | confirmed | none |
| 10 | AmpUp CRMArena-Pro | 57.6→76.7, $0.0066→$0.0033, Opus SQL-only 67.3 | same (330 questions) | confirmed | none |
| 10 | CRMArena note writer | "notes written by an unnamed stronger model" | The page names **no** writer model at all | wrong (invented detail) | Drop "stronger model" |
| 10 | AmpUp ALFWorld | 97.8 / 82.8 / 79.1; $0.0029 / $0.0080 / $0.0062 | same (134 games; 60 practice games) | confirmed | none |
| 10 | AmpUp variance | — | no seeds or variance reported; the post says code and per-task scores are on GitHub | note | none |
| 11 | AutoDAN-Turbo ASR | 57.7 vs Rainbow 33.1, TAP 26.0, PAIR 22.8; GPT-4-1106 88.5→93.4 with 77 human strategies; transfer drop <4%; no library ablation | same | confirmed | none |
| 11 | AutoDAN-Turbo queries | 6.72 vs 52.56 per successful attack | same, but **6.72 is with the Gemma-7B attacker**, not Llama-3-70B. Successful attempts only | confirmed, needs attacker caveat | Name the Gemma-7B attacker |
| 11 | AutoDAN-Turbo venue | ICLR-25 | arXiv comment: "ICLR 2025 Spotlight" | confirmed | none |
| 12 | Agent S | OSWorld 11.21→20.58; ablation 26.15 / 21.41 / 18.46 / 13.85 (65 tasks) | same. The ablation baseline is 10.77, and w/o web knowledge is 16.80 | confirmed | none |
| 12 | Agent S venue | none claimed | no venue on the arXiv page | n/a | none |
| 12 | Agent S3 | GPT-5 62.6→69.9; Mini 49.8→60.2; GPT-5 + Opus 4.5 72.6; human 72.36; $0.72 / $0.11 / $0.03; 17.5 h | same. 62.6 is a mean over 10 runs; wall-clock is 17 h 33 min; 100-step budget; method name is "Behavior Judge (BJudge)" | confirmed | none |
| 13 | Copilot memory (Jan 15 2026) | merge rate 83%→90%, p<0.00001, live A/B | "90% with memories vs. 83% without", p<0.00001, A/B test on the coding agent. Code review: positive feedback 75→77%. Offline: precision +3%, recall +4% | confirmed | none |
| 14 | Think tool, airline | table 0.332 / 0.412 / 0.404 / 0.584; text 0.370 and 0.570 | The raw HTML confirms the conflict. Text: "0.570 … compared to just 0.370 for the baseline—a 54% relative improvement". Table: 0.584 and 0.332. The 54% matches the text (0.570/0.370), not the table (+76%) | **unresolvable: the source contradicts itself** | Use the table, footnote the conflict, don't quote 54% |
| 14 | Think tool, retail | 0.783 / 0.770 / 0.812 | table and text agree | confirmed | none |
| 15 | Economic Index, Sep 2025 | 77% automation, 12% augmentation; mode definitions; ~5% develop/eval AI | all verbatim | confirmed | none |
| 15 | Economic Index, Jan 2026: Directive and success | Directive 64% vs 32%; success 49% vs 67% | verbatim | confirmed | none |
| 15 | Economic Index, Jan 2026: Computer & Math | 52% of API | Ch. 2 says 52% vs 36%; Ch. 1 says "nearly half", 46% in November | confirmed with caveat | Say which chapter |
| 15 | Economic Index, Jan 2026: Office/admin | 13% of API | Ch. 1: 13% in November; Ch. 2: 15% API vs 8% Claude.ai | partly | Give the chapter, or use 15% |
| 15 | Economic Index, Jan 2026: quote | "email management, document processing, CRM, and scheduling" | source says "customer relationship management", not "CRM" | wrong quote | Fix the quote |
| 15 | Menlo 2026 (Nov 3) | $34.0B / $25.0B / $10.1B / $8.8B; CS $2.7B, IT $1.6B, sales $1.4B, marketing $1.2B, HR $0.9B | same. Menlo discloses Anthropic as a portfolio company. Survey of "nearly 400" decision-makers, Morning Consult, Sep 8–26 2026 | confirmed | none |
| 15 | LangChain State of AI Agents | 58% / 53.5% / 45.8%; 1,300+; 2026 page date, 2024 survey | same (page dated 12 Jun 2026; text says "state of AI agents in 2024") | confirmed | none |
| 15 | Measuring Agents in Production (2512.04123 v4) | 68% ≤10 steps; 70% prompting; 48 / 44 / 42% domains; 52.2% internal; 89.7% databases | all verbatim. Sample: 306 responses → 86 deployed systems, plus 20 case studies | confirmed | none |
| 15 | Same paper, quote | "background automation of human workflows" | phrase not found in the first ~200k of 213k chars; closest is "asynchronous background processes" | unverifiable, likely paraphrase | Remove the quote marks |
| 15 | MemoryAgentBench | four competencies, findings, "all methods fail on the multi-hop" | verbatim (at most 28% on multi-hop); preprint, no venue | confirmed | none |
| 15 | Hu et al. 2512.13564 | factual / experiential / working definitions; Legal/compliance and Math/coding/games mappings | all verbatim (v2, 13 Jan 2026) | confirmed | none |

### Framing that overstates the source

1. **The Agent KB headline uses the step budget that most favours it.** 30.0→46.7 (+16.7) holds at 50 iterations. At 100 iterations the gain is 41.3→48.3 (+7.0). "Memory beat doubling the step budget" is true, but the slide should show both gains.
2. **The AWM "23.5→35.5" is not a with/without-memory ablation.** 23.5 is another paper's BrowserGym agent. The 51.1% relative gain is against the "top published method".
3. **Pattern 1 and the τ² row compare papers that were not controlled against each other.** "Raw retrieval for small models, distilled playbooks for a frontier solver" sets MemComposer (Qwen-4B and Ministral-8B) against DAEDALUS (GPT-5.4-mini), which use different harnesses and metrics. No single paper tests model tier × memory type. Only ReasoningBank vs Synapse and the AmpUp arms are same-paper, same-harness comparisons.
4. **In DAEDALUS, the result that ReasoningBank and ACE hurt comes from the competitor's own reimplementations, on one benchmark.** Don't state it as "two well-known methods hurt" without that caveat.
5. **SOC: "frontier models show no TTC benefit" is wrong in two ways.** Self-Consistency beats Direct-Prompt in 4 of 6 pairs. And the paper tests reasoning strategies, not memory, with GPT-4.1, GPT-5.4 and Haiku.
6. **The vendor sources read like studies.** AmpUp (ORCA, CRMArena, ALFWorld) has no seeds or variance. CRMArena has 330 questions, and "Haiku with notes beats Opus" is one run. Copilot is a vendor A/B test with an unstated n. The think-tool post contradicts itself. Elastic has n=4. Hatchery and the Anthropic posts are vendor sources. Menlo is an Anthropic investor. The Economic Index is Anthropic's own traffic data.
7. **Venue tags.** These are wrong or unconfirmed:
   - EnterpriseOps-Gym "ICML-26" is not on arXiv; tag it as arXiv.
   - The arXiv abstract-page comments confirm ReasoningBank (ICLR 2026), ACE (ICLR 2026), LightMem (ICLR 2026, though the report tags it arXiv), LongMemEval (ICLR 2025) and AutoDAN-Turbo (ICLR 2025 Spotlight).
   - Agent KB, AWM, Agent S, Agent S3, MUSE, DAEDALUS, MemComposer, MemoryAgentBench and the SOC paper show no venue. Tag them as preprints.
8. **Small subsets presented as general results.** MUSE's hard set is 12 tasks and its transfer test is 18. The Agent S ablation is 65 tasks.
9. **Best-of-N shown next to pass@1.** The MaTTS Shopping 55.1 is Best-of-N, while the Table 1 MaTTS numbers are pass@1. Don't mix them on one axis.
10. **AutoDAN-Turbo's query count is not a like-for-like comparison.** 6.72 is from a different attacker (Gemma-7B) than the headline ASR (Llama-3-70B), and it counts successful attempts only.
11. **Oracle human plans are not memory.** EnterpriseOps-Gym shows the upper bound a perfect plan gives. It is not evidence that procedural memory works there.

Working files (raw think-tool HTML, Hu et al. HTML) are in (scratch, not kept) .