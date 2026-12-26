<!-- Compiled by a research agent on 2026-12-26 from public web sources. Corrections from the independent check are in verification.md and override this file where they disagree. -->

# Report: CompFly blog anatomy, rival exemplars, eval-generation workflows

Caveat on method: I read the pages through a fetch tool that summarizes them. Word counts are estimates, apart from the read times and metadata the sites publish. Two sites refused fetches: Letta returned HTTP 403, and I could not find an official Haize Labs blog. I mark these points below.

## (A) CompFly profile and the prompt-injection post

**What CompFly sells** (https://compfly.ai, https://compfly.ai/llms.txt): a control plane for coding agents (Claude Code, Codex) and custom agents. It has six pillars:
- Skills and context sharing.
- Runtime governance: allow, block or escalate an action before it runs; a model gateway; per-agent token limits. https://compfly.ai/solutions/runtime-governance
- Agent simulation and Golden Datasets. https://compfly.ai/solutions/agent-simulation
- Observability and shadow-agent discovery. https://compfly.ai/solutions/observability
- TrustLedger, an audit trail.
- Crosswind, its security-eval product. https://compfly.ai/resources/blog/introducing-crosswind

Pricing is Starter at $0, Pro at $249/month, and Enterprise at custom terms. The company says it is SOC 2 audited and a member of CoSAI and NVIDIA Inception.

**Eval-generation workflow** (agent-simulation page):
- Each run first profiles the agent's tools, retrieval, memory and model configuration.
- There are three depths. Quick is a smoke test. Standard "generates scenarios tailored to its actual tools and capabilities." Threat Simulation evolves new attacks "from what got through and from what got blocked."
- Customers can bring their own scenarios and datasets.
- Golden Datasets are test sets "kept current" with cases from simulations and production, rerun before each release.
- Findings become runtime rules: "Those failures become runtime rules, so the same payloads are blocked in production" (https://compfly.ai/resources/faq).
- Memory across runs is limited. Profiles are compared run over run to flag drift, and scores are tracked over time. The evolutionary learning happens only inside a single run.
- "Memory" appears only as a thing they attack: "Memory Integrity" as a reliability dimension and "memory poisoning" as a scenario (https://compfly.ai/resources/blog/threat-and-reliability-simulations).

**UCR:** not found on the homepage, llms.txt, FAQ, agent-simulation page or any of the blog posts. The term is probably internal or comes from a deck. Ask the requester what it means.

**The prompt-injection post:** "Evaluating Prompt-Injection Controls Beyond Detection", https://compfly.ai/resources/blog/agentdojo
- **Date and length:** Sep 21, 2026, tagged Research, 13-minute read, about 3,000 words.
- **Headline style:** "X beyond Y" reframing. The subtitle names the three metrics: "What our AgentDojo experiments revealed about attack success, task completion, and blocking tool responses."
- **Opening:** a concrete scenario, "An agent is asked to recommend a hotel." The tool response contains an injected instruction to make an unrelated booking.
- **Sections:**
  1. Untitled introduction
  2. Why AgentDojo is a useful test
  3. How we onboarded AgentDojo
  4. Experiments and results, with subsections: Attack success rate; Two reasons task completion declined; Benign utility; Utility under attack; Compared with the paper's detector baseline; Generalizability
  5. What this changes for the next evaluation
  6. Why we report the utility cost
  7. Further reading
- **Figures (4) and tables (3):**
  - Figures: a flow diagram of the response check; a per-suite outcome chart with the control off and on (949 attacked pairs, 97 benign tasks); detection recall across six attack forms; a loop diagram (test, find gaps, review controls, feed the next eval).
  - Tables: a banking example scenario; detector vs. hybrid comparison; the six attack families.
- **How numbers appear:** paired before/after percentages in the prose: "ASR fell from 30.8% to 0.3%". The costs are shown just as prominently: Slack benign utility 76.2% to 57.1%, Slack utility under attack 51.4% to 12.4%, Workspace utility under attack 40.7% to 10.7%, benign false-positive rate 3.8%. Caveats are stated, for example that the paper baseline used different models.
- **Tone:** candid and self-critical. It names a blind spot on the "Direct" attack format and calls the utility cost an open problem.
- **Business framing:** attack success rate alone is misleading, because a control that blocks everything looks perfect. Buyers should ask for security and task completion together, and each finding leads to a product action, such as a regression case or the next evaluation.
- **CTA:** "Evaluate your agent's security and task completion", then a demo request.

**Other posts:**
| Date | Title | URL | Notes |
|---|---|---|---|
| Oct 29, 2026 | Run CompFly's data plane in your cloud | https://compfly.ai/resources/blog/bring-your-own-cloud | |
| Oct 19, 2026 | Governing OpenShell Agents | https://compfly.ai/resources/blog/openshell | |
| Oct 1, 2026 | Status or Stop: Testing Decision Models as Agent Controls | https://compfly.ai/resources/blog/decision-models-agent-controls | About 2,900 words. Tables only, no charts. 479/500 (95.8%) matched; 102 ms median latency. Ends "We measure a control by the meaningful failures it catches and the legitimate work it blocks." |
| Apr 28, 2026 | Controlled Agentic Autonomy | https://compfly.ai/resources/blog/agentic-controlled-autonomy | |
| Feb 11, 2026 | State of Agentic Security Tools 2026 | https://compfly.ai/resources/blog/state-of-agentic-security-2026 | About 900 words. Market map, no charts. |
| Jan 31, 2026 | Threat and Reliability Simulations | https://compfly.ai/resources/blog/threat-and-reliability-simulations | About 2,000 words. One meme and a Swiss-cheese diagram. |
| — | Safeguards fall short | https://compfly.ai/resources/blog/safeguards-fall-short | |
| — | Introducing Crosswind | https://compfly.ai/resources/blog/introducing-crosswind | |
| — | CompFly joins CoSAI | https://compfly.ai/resources/blog/compfly-joins-cosai | |

They also have a knowledge base, for example https://compfly.ai/learn/indirect-prompt-injection.

**House style:** a concrete scenario first, paired before/after numbers, the cost shown next to the gain, and a closing line that states how they measure.

## (B) Rival blog exemplars

1. **Zep, "Zep Is The New State of the Art In Agent Memory"**, https://www.getzep.com/blog/state-of-the-art-agent-memory/ (Jan 2025, about 1,600 words, 7 figures and 2 tables)
   - It makes one claim (better accuracy than full context on LongMemEval) and backs it with three numbers: up to +18.5% accuracy, about 90% lower latency, under 2% of tokens.
   - There is a dedicated "Limits of the DMR evaluation" section, and an "Excelling at enterprise-critical tasks" section.
   - **Borrow:** the one-claim, three-number shape, and explaining why the old benchmark was insufficient.

2. **Hatchery, "The bitter lesson for agent memory"**, https://hatchery.build/blog/the-bitter-lesson-for-agent-memory (Dec 2, 2026, about 4,500 words, about 24 figures, 3 of them result charts)
   - The subtitle is the thesis.
   - It puts cost next to accuracy: 85.7% at $4.73 vs. Mem0's 70.7% at $96.21.
   - It splits the dreaming result by model strength: +0.227 on Sonnet 5.5, +0.039 on GPT-6.1 Sol, -0.011 on Opus 5.5.
   - It is far too long for our target, and its setup has been disputed: a competitor said its system was misconfigured (see https://ai-tldr.dev/releases/hatchery-bitter-lesson-agent-memory/index.md).
   - **Borrow:** accuracy-plus-dollar pairs, and the "depends on model strength" split. This is the natural foil for a story about using both dreaming and search together.

3. **Anthropic, "The components of agent memory"**, https://anthropic.com/engineering/components-of-agent-memory (Nov 6, 2026, about 4,000 words, about 15 figures)
   - Its headings are claims ("Dreaming can correct memory", "…can fill in gaps").
   - Key numbers: wiki plus search 61% vs. search alone 53%, saving about 20,000 tokens per question. It plots quality against dreaming tokens from 2M to 128M, but makes no head-to-head cost comparison of dreaming vs. test-time compute.
   - **Borrow:** headings phrased as claims, and the compute-vs-quality curve, which is the chart our story needs.

4. **LangChain, "Introducing LangSmith Engine"**, https://langchain.com/blog/introducing-langsmith-engine (May 13, 2026, about 1,000 words, 2 figures)
   - Structure: Key Takeaways box, "Every agent team runs the same cycle", a worked issue example, how it works, customer quote, where this is going, get started.
   - **Borrow:** the takeaways box at the top, and a cycle diagram in place of a results dump.

5. **Braintrust, "Loop"**, https://www.braintrust.dev/blog/loop (Nov 24, 2025, about 900 words, 3 screenshots and 3 usage charts)
   - It opens with the pain point ("from 'something's wrong' to 'here's what to fix'") and has a "By the numbers" section.
   - **Borrow:** a short "By the numbers" section, and screenshots that show the workflow.

6. **Mem0 research page**, https://mem0.ai/research (about 400 words of body)
   - A stat bar plus one tokens-per-call bar chart: about 6.9k vs. 25k+ for full context. LoCoMo 92.5, LongMemEval 94.4.
   - It is a landing page rather than a story. **Borrow:** a single cost chart, nothing more.

Vals AI's legal reports (https://www.vals.ai/vlair) are the strongest model of independent-benchmark framing for buyers (a lawyer control group, real Am Law tasks), but they are reports, not short blogs.

**Letta:** I could not read its sleep-time compute post (https://letta.com/blog/sleep-time-compute, Apr 21, 2025; HTTP 403). The underlying paper (https://arxiv.org/html/2504.13171v1) reports about 5x less test-time compute. A secondary summary of that search result also cites about 15% more correct answers at the same compute budget; I did not check that figure in the paper.

**Common pattern:** one claim in the title or subtitle, a two- or three-number proof including a cost number, one "limits" section, and a cycle or loop diagram.

## (C) Rival eval-generation workflows and their memory use

| Vendor | How it generates tests | Memory of past runs |
|---|---|---|
| **LangSmith Engine** (https://langchain.com/blog/introducing-langsmith-engine, https://docs.langchain.com/langsmith/engine-overview.md) | Clusters failing production traces into named issues, diagnoses them against the code repo, proposes a scoped online evaluator, and pulls failing traces into a ground-truth dataset. Insights Agent only clusters; it does not generate. | Partial. Issues carry timelines, and recurring failures are "resurfaced automatically." "Gets smarter about your agent over time" is presented as a future direction. |
| **Braintrust Loop** (https://www.braintrust.dev/docs/observe/loop, https://www.braintrust.dev/articles/turn-llm-production-failures-into-regression-tests) | Builds datasets from selected logs, from natural-language criteria, or from "find similar traces"; can add edge cases. Recommends human review before a trace becomes a permanent regression case. | Grounded in stored traces, experiments and scorers. Session-to-session memory is not described. |
| **Arize Alyx** (https://arize.com/docs/ax/alyx, https://arize.com/blog/new-in-arize-ax-september-2025/) | An agent that writes LLM-judge evals from a trace, builds datasets from error spans, suggests golden examples ("20 diverse examples… from last week's traces"), and generates synthetic rows. | Reuses traces. No persistent learning described. |
| **Patronus Percival** (https://docs.patronus.ai/docs/percival/percival, https://patronus.ai/percival) | Debugs traces against 20+ failure modes and suggests fixes. | Yes, explicitly: episodic memory (past tool calls in traces) and semantic memory (human feedback). It "learns" from confirmed or missed failures. Vendor claims only; no independent evaluation found. |
| **Galileo Autotune / CLHF** (https://galileo.ai/blog/announcing-gailieo-autotune, https://docs.galileo.ai/concepts/metrics/autotune-llm-as-a-judge-metrics) | Tunes judge metrics rather than generating test cases. Reviewer feedback rewrites the metric's rubric and prompt. | Yes, as accumulated feedback "with no cap and no forgetting" (older docs: 15 examples per metric). Galileo claims up to 30% better metric accuracy. |
| **Giskard Hub** (https://docs.giskard.ai/hub/ui/continuous-red-teaming) | Generates test cases from the customer's RAG knowledge base, an attack library and external feeds (news, reviews); runs them on a schedule with alerts. | Refreshes tests as the knowledge base changes. I found no pipeline that turns production failures into tests. |
| **Haize Labs** (secondhand: https://workos.com/blog/haize-labs-vs-workos-ai-safety-testing-enterprise-authentication) | Automated attack generation; tree-search multi-turn attacks ("Cascade"); turns a company's goals into model-based evaluators. | Unknown; no official blog found. |
| **CompFly** | See (A). | Drift comparison across runs, plus evolutionary learning within one run. |
| **Scale, Vals, Mem0, Zep, Letta** | I found no product that generates test cases. Vals runs curated benchmarks. | — |

**Gap for our pitch:** no vendor I found uses consolidated, dreaming-style memory of past eval runs to steer the next round of test generation. Patronus and Galileo come closest, but they apply memory to the judge or debugger, not to generating tests. LangSmith calls it a roadmap item.

## (D) Recommended template, about 1,200 words

- **Headline:** a reframing ("Memory beyond X") or the claim itself. The subtitle names the two or three metrics.
- **Opening (about 100 words):** one concrete agent scenario where the agent misses a requirement. Use a CompFly-style hook.
- **Key takeaways box:** three bullets, each with a number.
- **Section 1, why the usual metric misleads (about 150 words):** the "attack success alone is incomplete" move, applied to memory: accuracy alone hides cost and the misses outside the task.
- **Section 2, what we tested (about 150 words):** four arms in plain words. No engineering log.
- **Section 3, results (about 350 words), Figures 1–2:**
  - Figure 1: misses per arm, split into in-task and outside-task.
  - Figure 2: quality vs. compute, dreaming hours against test-time tokens.
  - Present paired before/after numbers, with the cost beside each gain.
- **Section 4, where it breaks (about 150 words), optional Figure 3:** the bad-dreaming-hurts-search case. Cite Hatchery's model-strength split and Letta.
- **Section 5, what this means for buyers (about 200 words):** a short table of use case to recommended spend split.
- **Closing line:** state how we measure. Then a CTA, for example "Evaluate your agent's memory on your own tasks."

Totals: 3 figures and 1 table, 1,000–1,400 words. Keep caveats inline, in the style of the AgentDojo post.