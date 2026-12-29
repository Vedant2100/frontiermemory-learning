<!-- Research report, 2026-12-29: how the literature and industry categorise agent workflows, and which task properties drive memory choice. Not yet independently verified. -->

## Agent workflow categories with sources, and a proposed recommendation table (web research, 2026-12-28)

**Short answer:** No published taxonomy names workflow types and pairs each with a memory choice. Several sources do provide grounding in two halves:
- **Workflow families** come from usage and spend data: Anthropic Economic Index, Menlo, LangChain, Measuring Agents in Production, Google Cloud.
- **Task properties that should drive memory choice** are named in the memory papers: how predictable the queries are, whether the workflow recurs, how fast facts change, how strong the model is, and whether answers need synthesis across documents.

So the rows of the table should be workflow families from the industry data. The four made-up rows mixed two kinds of thing: "facts that change" and "cheaper model" are task properties, not workflows. Those belong in columns.

I read everything below on the page itself, not from search snippets, except where marked.

---

### A. Candidate category schemes

**1. Anthropic Economic Index: collaboration modes and O\*NET task groups.** Empirical, measured on Claude traffic.
- Sep 15, 2025, https://www.anthropic.com/research/anthropic-economic-index-september-2025-report
  - Automation is "interaction patterns focused on task completion". It has two modes:
    - Directive: "Users give Claude a task and it completes it with minimal back-and-forth"
    - Feedback Loops: "Users automate tasks and provide feedback to Claude as needed"
  - Augmentation has three modes: Learning, Task Iteration, Validation.
  - On the first-party API, 77% of transcripts are automation and 12% augmentation.
- Jan 2026, https://www.anthropic.com/research/anthropic-economic-index-january-2026-report
  - It adds "economic primitives": task complexity (estimated human hours), human and AI skills, use case (work, coursework, personal), AI autonomy (1–5) and task success.
  - On the API, Directive is 64% (32% on Claude.ai). Computer and mathematical tasks are 52% of API records.
  - Office and administrative tasks are 13% of the API, covering "email management, document processing, CRM, and scheduling".
  - Task success is 49% on the API vs 67% on Claude.ai.

**2. Anthropic "Building effective agents": workflow patterns.** Conceptual. Dec 19, 2024, https://www.anthropic.com/engineering/building-effective-agents
- Workflows: "systems where LLMs and tools are orchestrated through predefined code paths"
- Agents: "systems where LLMs dynamically direct their own processes and tool usage"
- The five patterns and when each fits:
  - Prompt chaining: "can be easily and cleanly decomposed into fixed subtasks"
  - Routing: "distinct categories that are better handled separately"
  - Parallelization
  - Orchestrator-workers: "complex tasks where you can't predict the subtasks needed"
  - Evaluator-optimizer: "particularly effective when we have clear evaluation criteria"
- Agents suit "open-ended problems where it's difficult or impossible to predict the required number of steps."
- The appendix names customer support and coding agents. Coding is a fit because results can be checked with automated tests.

**3. Industry spend and adoption by function or use case.** Empirical.
- **Menlo Ventures, State of Enterprise AI 2026.** Nov 3, 2026, https://menlovc.com/perspective/2026-the-state-of-enterprise-ai. Menlo invests in Anthropic.
  - Spend: coding $34.0B, chatbots $25.0B, vertical $10.1B, other horizontal $8.8B.
  - Departmental: customer success $2.7B, IT $1.6B, sales $1.4B, marketing $1.2B, HR $0.9B.
  - Agent use cases it names: customer support, IT help desk, sales research and CRM, coding/SRE, legal review, healthcare.
- **Menlo 2025.** Dec 9, 2025, https://menlovc.com/perspective/2025-the-state-of-generative-ai-in-the-enterprise/
  - Spend splits into departmental $7.3B, vertical $3.5B and horizontal $8.4B.
  - Coding was 55% of departmental spend; customer success was 9%.
- **LangChain State of AI Agents.** https://www.langchain.com/stateofaiagents, 1,300+ respondents.
  - Research and summarization 58%, personal productivity 53.5%, customer service 45.8%.
  - The page carries a 2026 date but describes a 2024 survey.
- **LangChain State of Agent Engineering.** https://www.langchain.com/state-of-agent-engineering
  - 1,106 responses, collected Nov 3 to Dec 7, 2026.
  - Its chart data was not in the page text. It says memory is among teams' top harness priorities.
- **Google Cloud catalog.** Conceptual. https://cloud.google.com/transform/101-real-world-generative-ai-use-cases-from-industry-leaders, last updated Apr 22, 2026.
  - Six agent types: "Customer, Employee, Creative, Code, Data, and Security". The page gives no definitions.

**4. Measuring Agents in Production (Pan et al.).** Empirical: 20 case studies plus a practitioner survey. arXiv 2512.04123, v4 Jun 2026, https://arxiv.org/html/2512.04123
- Domains: "Finance & Banking (44%), Technology (48%), and Corporate Services (42%) lead."
- "68% execute at most 10 steps before human intervention"
- "70% rely on prompting off-the-shelf models instead of weight tuning"
- Internal employees are the largest user group (52.2%).
- 89.7% of systems ingest from databases.
- Agents mostly do "background automation of human workflows".

**5. Memory competencies, measured by benchmarks.** Empirical.
- **MemoryAgentBench** (Hu, Wang, McAuley), arXiv 2507.05257, https://arxiv.org/html/2507.05257
  - Accurate Retrieval: "extract the correct snippet in response to a query"
  - Test-Time Learning: "incorporate new behaviors or acquire new skills during deployment, without additional training"
  - Long-Range Understanding: "integrate information distributed across extended contexts (≥ 100k tokens)"
  - Selective Forgetting: "revise, overwrite, or remove previously stored information when faced with contradictory evidence"
  - Findings: RAG agents are better on retrieval; long-context models are best on test-time learning and long-range understanding; "all methods fail on the multi-hop" selective-forgetting tasks.
- **LongMemEval**, arXiv 2410.10813, https://arxiv.org/abs/2410.10813
  - Five abilities: "information extraction, multi-session reasoning, temporal reasoning, knowledge updates, and abstention"

**6. Memory-type taxonomies.** Conceptual.
- **CoALA** (Sumers et al.), TMLR 02/2024, https://arxiv.org/abs/2309.02427. I read the full PDF.
  - Episodic memory "stores experience from earlier decision cycles".
  - Semantic memory "stores an agent's knowledge about the world and itself".
  - Procedural memory covers weights plus agent code. Writing to it "is significantly riskier than writing to episodic or semantic memory".
  - Environments are physical, dialogue, and digital.
  - It does **not** map memory types to task types.
- **Memory in the Age of AI Agents** (Hu et al.), Dec 2025 / Jan 2026, https://arxiv.org/html/2512.13564
  - Factual memory "records knowledge from agents' interactions with users and the environment".
  - Experiential memory "incrementally enhances the agent's problem-solving capabilities through task execution". It splits into case-based, strategy-based (insights, workflows) and skill-based.
  - Working memory "manages workspace information during individual task instances".
  - The only explicit mapping is by memory form, not function. Token-level memory suits "Legal, compliance, and other high-stakes domains requiring verifiable provenance". Parametric memory suits "Mathematical reasoning, coding, games".
- **Huang et al. (TMLR 2026)**, arXiv 2602.06052, https://arxiv.org/abs/2602.06052
  - Splits memory into "user-centric personalization and agent-centric experience".
  - Names "agentic coding, deep research, and computer use" as its target settings.

Benchmarks grouped by role or domain, as supporting evidence:
- **TheAgentCompany**, https://arxiv.org/html/2412.14161
  - Roles: SDE 69 tasks, PM 28, HR 29, Admin 15, DS 14, Finance 12.
  - "DS, Admin, and Finance tasks are the lowest". These tasks are "usually private data within companies".
- **tau-bench**, https://arxiv.org/abs/2406.12045
  - Tests following domain policy rules with simulated users.
  - "pass^8 <25% in retail"
- **Wang et al. survey**, https://arxiv.org/abs/2308.11432
  - Groups applications into "social science, natural science, and engineering". This is too coarse to use.

---

### B. Task properties that drive memory choice

**Named by the literature:**
- **How predictable the queries are.** Sleep-time compute finds "predictability of the user query to be well correlated with the efficacy of sleep-time compute". It cuts cost per query 2.5x by "amortizing sleep-time compute across related queries". https://arxiv.org/abs/2504.13171
- **Recurring, reusable procedure.**
  - Agent Workflow Memory: "reusable task workflows from past experiences", +24.6% and +51.1% relative on Mind2Web and WebArena. https://arxiv.org/abs/2409.07429
  - AFTER benchmark, arXiv 2606.23127 (Jun 2026), https://arxiv.org/abs/2606.23127:
    - "procedural memory delivers consistent gains in industrial workflows" (382 enterprise tasks, 6 roles).
    - Caveat: some skills "become specialized to role-specific workflows and lose effectiveness under transfer".
- **Fact volatility.**
  - LongMemEval: "knowledge updates". MemoryAgentBench: "selective forgetting".
  - Anthropic, Nov 6, 2026, https://www.anthropic.com/engineering/components-of-agent-memory: "Memory can also drift and become irrelevant as the environment changes". It suggests focusing dreaming "on information that's likely to change" or tuning cadence "based on how often memories are accessed".
- **Model strength.**
  - Same Anthropic post: "steering helped older models the most". "For stronger models, giving them freedom to judge salience was more effective than setting fixed rules in advance".
  - Hatchery's CL-Bench gains for weaker models are a vendor claim, already in our notes.
- **Single-document lookup vs multi-document synthesis.** Same Anthropic post: the wiki helped where "more than half [of criteria] needed Claude to find information across several documents". "brief criteria often could be retrieved with a text search from a single document".
- **Clear evaluation criteria.** Named in "Building effective agents" for evaluator-optimizer and coding. Using it to gate written memory is my inference, supported by 2605.12978 in our existing notes.

**My inference:** which property values each industry workflow family has (for example, that support is high-recurrence and policy-bound). Each industry source names the family; none measures its recurrence or volatility.

---

### C. Recommended rows (7)

Make the properties columns (recurrence/predictability, fact volatility, model tier, single-doc vs synthesis) and these workflow families the rows:

1. **Software engineering / coding agents.**
   - Sources: Menlo ($34.0B); Economic Index (52% of API); Google "Code"; Building effective agents (verifiable by tests).
   - Properties: novel tasks, testable output, usually a frontier model.
   - Lean: search over the raw log, plus small injected procedure for repo conventions.
2. **Customer support / service conversations.**
   - Sources: Menlo customer success $2.7B; LangChain 45.8%; tau-bench (policy rules); Building effective agents appendix.
   - Properties: recurring policy procedure, high volume, account facts that change.
   - Lean: procedure written offline and gated by an eval, plus search over the account record.
3. **IT help desk / back-office administrative automation (email, documents, CRM, scheduling).**
   - Sources: Economic Index Office and Administrative 13% of API plus Directive mode; Menlo IT $1.6B; TheAgentCompany Admin/Finance; AFTER; Measuring Agents in Production.
   - Properties: recurring and private (not in training data), so workflow memory fits (AWM, AFTER).
   - This is the best-grounded row for memory built ahead of time.
4. **Research / knowledge synthesis (deep research, knowledge management).**
   - Sources: LangChain 58%; Huang et al. "deep research"; Anthropic components (multi-document).
   - Lean: a consolidated wiki when queries are predictable and need synthesis; search otherwise.
5. **Personal / user-centric assistants.**
   - Sources: LangChain 53.5%; Huang et al. user-centric memory; LongMemEval knowledge updates.
   - Properties: volatile user facts.
   - Lean: search over the record, with consolidation gated against stale facts.
6. **Data / analytics agents.**
   - Sources: Google "Data"; TheAgentCompany DS. The memory evidence is vendor-only (Fivetran/dbt, in enterprise-split.md).
   - Properties: stable schema, so a semantic layer built offline fits.
   - Optional row.
7. **Eval / test generation.** Not a category in any source. The closest is the Economic Index Sep 2025 API cluster "developing and evaluating AI systems (~5%)" plus the evaluator-optimizer pattern. Label it as our own sub-case of coding / AI development, and don't present it as a literature category.

Drop the current rows "facts that change" and "cheaper model" as rows. Make them columns: fact volatility and model tier.

---

### D. Could not open or incomplete

- **McKinsey:** "State of AI 2025" and "Seizing the agentic AI advantage" both timed out. The function claim (IT and knowledge management lead agent use, with service desk and deep research as examples) comes only from a search summary. Don't cite it until it is opened.
- **Gartner:** not attempted; usually paywalled.
- **AgentBench:** I read only the abstract, which doesn't list or group the 8 environments. Its finding: a "significant disparity" between commercial models and OSS models ≤70B.
- **OpenRouter 2026:** the 39-task category definitions were empty in the page text. Only software implementation 18% and classification/tagging 16% of classified tokens were readable.
- **Partial reads:**
  - LangChain 2026: chart percentages not in the text.
  - Measuring Agents in Production: full domain figure not in the text.
  - Hu et al. 2512.13564: definitions of the experiential subtypes not reached; text truncated.

I edited no files. Scratch text of CoALA: (scratch copy, not kept).