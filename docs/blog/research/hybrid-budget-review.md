<!-- Independent review, 2026-12-29, of hybrid-mechanism.md and budget-split.md: completeness gaps, 13 numbers checked against primary sources, verdict on the CompFly budget rule. Where it disagrees with those two reports, this file wins. -->

## Review of hybrid-mechanism.md and budget-split.md

**Summary.** Almost every number holds up, but the evidence has two problems.
- **SkillsBench.** The "self-generated skills give no benefit" line comes from v1–v3 of SkillsBench. The current v4 (14 Jun 2026) dropped that line and changed +16.2 to +16.6.
- **Proactive-compute paper.** The two reports lean on arXiv 2612.00191, but they skipped the two findings in it that bear most on Q1:
  - **Retrieval at matched size matches or beats the study.** At matched prompt size, dense retrieval matches or beats the offline study.
  - **Corrupted studies.** Cheap executors copy errors from a corrupted study, and more test-time compute cancels the effect.

The CompFly budget rule has a sound structure. Its percentages and thresholds are guesses, and two of its anchors are mis-cited.

Pages I could not open: none this time. I did not retry letta.com, since the earlier agents got 403. The nebelwelt.net PDF has a bad TLS certificate on the www host, so I read it from the bare domain.

### A. Gaps, most important first (all URLs opened)

1. **The proactive-compute paper's own study-vs-retrieval table (Table 12) and planted-error test (App. F.2)** — https://arxiv.org/html/2612.00191
   - At T=64 with a 16k prompt: SWE-QA-Pro study 0.75 vs dense retrieval 0.73; StudyBench 0.08 vs 0.32; Harvey 0.22 vs 0.41.
   - At T=64 the solver copies a planted wrong answer 71% of the time; at T=16k it is 7%, where "a corrupted study is worth no study".
   - Why it matters: this is the most direct same-paper evidence on dream vs search. It also gives a measured link between bad dreams and test-time compute: test-time budget protects against bad dreams. Neither report uses it.
   - The Harvey break-even also depends on the study being cached as a shared prompt prefix (2.4 tasks; $4.23→$1.66).
2. **Snell et al. 2024, compute-optimal test-time scaling** — https://arxiv.org/abs/2408.03314
   - The best test-time allocation depends on prompt difficulty: more than 4x efficiency over best-of-N.
   - Test-time compute beats a 14x larger model only where the base model already has non-trivial success.
   - Why it matters: this is the canonical "spend offline (pretraining) vs online" tradeoff, and the obvious template for a per-difficulty dream/test-time split. Missing from all eight files.
3. **Sardana et al., "Beyond Chinchilla-Optimal"** — https://arxiv.org/abs/2401.00448
   - It amortizes training cost over expected inference demand (about 1B requests). That is exactly the P/n + T* break-even the reports use, and the established prior art for it.
   - Also missing: inference scaling laws (Wu et al., https://arxiv.org/abs/2408.00724) and repeated sampling with a verifier (Large Language Monkeys, https://arxiv.org/abs/2407.21787). The latter matters because eval generation has a cheap verifier, which favours test-time sampling.
4. **Cartridges / self-study (Eyuboglu et al.)** — https://arxiv.org/abs/2506.06266
   - Offline synthetic self-study over a corpus, amortized across queries: 38.6x less memory and 26.4x throughput at ICL quality.
   - Why it matters: it is the closest analogue to what dreaming costs, it dreams into weights/KV rather than text, and it is not cited.
   - The broader "memory as weights" option is also absent: fine-tune vs RAG (https://arxiv.org/abs/2312.05934, RAG wins for new facts), SEAL self-edits (https://arxiv.org/abs/2506.10943), and RAG vs long context (https://arxiv.org/abs/2407.16833).
5. **Goodhart and adaptive overfitting in a loop that learns from its own evals.** Not covered anywhere.
   - "The Attacker Moves Second" (https://arxiv.org/abs/2510.09023): 12 defenses that reported near-zero ASR were bypassed at over 90% by adaptive attacks. Rules derived from past failures and re-tested by the same generator will look solved.
   - Reusing the same held-out slice every cycle leaks into it. Dwork et al.'s "reusable holdout" (arXiv 1506.02629) addresses this; I did not open it this session. This directly undermines gate 5 of the rule.
6. **Eval-generation prior art from labs.**
   - Perez et al., model-written evals (https://arxiv.org/abs/2212.09251) and "Red Teaming LMs with LMs" (https://arxiv.org/abs/2202.03286).
   - Anthropic Bloom (https://alignment.anthropic.com/2025/bloom-auto-evals) and Petri.
   - Diversity vs effectiveness: curiosity-driven red teaming (https://arxiv.org/abs/2402.19464) and OpenAI's multi-step RL red teaming (https://arxiv.org/abs/2412.18693).
   - Why it matters: this literature is the right justification for a share of the budget spent outside memory (it addresses diversity collapse). AFL++ schedules are not.
   - AgentDojo appears only as CompFly's blog; InjecAgent and τ-bench as eval sources are absent.
7. **Classic regression test selection and prioritization in CI, plus eval-subset selection.**
   - Elbaum, Rothermel and Penix, FSE 2014 (https://research.google/pubs/techniques-for-improving-regression-testing-in-continuous-integration-development-environments/).
   - tinyBenchmarks (https://arxiv.org/abs/2402.14992).
   - Why it matters: the "L1 replay ~10%" share should come from this mature literature, not from AFL++'s `-Z` share.
8. **Statistical power of evals**: Miller, "Adding Error Bars to Evals" (https://arxiv.org/abs/2411.00640). The "re-find ≥95% of L1" and "≥20 new failures" thresholds have no power analysis behind them. With about 20 items, 95% is not distinguishable from 85%.
9. **Prompt-caching economics** (https://platform.claude.com/docs/en/build-with-claude/prompt-caching).
   - Pricing: cache reads 0.1x (0.05x on Opus/Sonnet 5.5–5.6), writes 1.25x/2x.
   - Any change to the system prefix invalidates the cache.
   - Why it matters: a procedural layer kept in the prefix is nearly free to read, but every re-dream invalidates the cache. Dream cadence has a cost the rule ignores. The reports cite OpenRouter's 91% cache reads but never draw this link.
10. **GEPA/DSPy as costed "dreaming"** (https://arxiv.org/abs/2507.19457).
    - Reflective prompt evolution with measured rollout budgets: up to 35x fewer rollouts than GRPO, +10% over MIPROv2.
    - It appears only as ACE's comparison baseline. It is the most mature "offline compute → procedure" method with explicit budgets.
11. **Smaller gaps**:
    - Generative Agents reflection (https://arxiv.org/abs/2304.03442), the origin of reflection-based consolidation; not cited.
    - Memory poisoning through query-only interaction, MINJA (https://arxiv.org/abs/2503.03704). In CompFly the agent under test writes the generator's memory, so the target can poison the red-teamer. The reports cover poisoning only for the agent, not for the eval generator.
    - Search-based testing and EvoSuite-style archives, metamorphic testing, and continual-learning / forgetting literature are not cited (low priority).

### B. Number check (primary pages)

| # | Claim | Status | Note |
|---|---|---|---|
| 1 | T²-Cache 25.1→32.0 / 32.5→38.1; raw 26.2/33.8, Reflexion 27.1/34.2; 48% insertion; 11/12 fewer calls; correct→wrong 5.5–6.1%→1.6–2.1%; DeBERTa selector | Confirmed | Insertion is 48.9% (3B) / 48.1% (7B). The abstract uses a different harm metric ("union harm" 3.0→2.4) |
| 2 | Anti-Persistence: joint < trajectories in 7/9; 49.0/53.5/49.3/59.9; Llama ALF 33.3 vs 41.6; 26.7→54.7 | Confirmed | 26.7→54.7 is Table 2 (persist vs discard), not Table 1 |
| 3 | ExpeL 28/40, 36/50, 31/55, 39/59; GPT-3.5 insights 32, human 32 | Confirmed | Single-mode numbers are in prose only ("36%/31% and 50%/55%"); the mapping to modes is inferred from word order |
| 4 | Anthropic 48 / 53 / 61, about 20k tokens per question, 128M | Confirmed | 128M is a chart axis value; the body says 128 sessions |
| 5 | Proactive compute 9–11 / 13–37; Harvey 1.8–10.3; −42–61%; $4.23→$1.66; 66.1→72.2, 3.9 / 25.2; 46.9→4.5; 7x / 15x | Confirmed | "2–11 for short studies" in the rule mixes Harvey (2.4) with SWE-QA-Pro (9–11) |
| 6 | Sleep-time 2.5x at 10 queries, t=10, about 5x | Confirmed | "10 queries" is in Section 5.3, not the abstract |
| 7 | DAEDALUS $109.7 / $67.2, 44.3→60.2 (+15.9), mini +6.9, $3.2 vs ACE $7.6, 168 tasks, 90 sessions | Confirmed | The "34 runs" arithmetic is correct |
| 8 | AutoRedTeamer 0.69 vs 0.43 (random 0.12), 16 vs 24 queries, 19k vs 26k; 46% not in body; AutoDAN-Turbo 60k | Confirmed | The 60k is training-stage queries, shown in parentheses in Table 2 |
| 9 | ASTRA 71.9→48.5, 2.9→3.9, −6.5, tiers 134/116/168 | Confirmed | It is an average over 5 targets, not one model. The tier counts are "initial counts" |
| 10 | AFL++ 10% `-Z`, 40% explore / 20% exploit, about 4h sync, CI corpus advice, AFL_EXIT_ON_NO_NEW_EDGES | Confirmed | These shares apply to secondary instances; in CI it is 20% `-Z`. The exit variable is in the stable docs/envs.h but missing from the aflplus.plus web page |
| 11 | Herrera 62,726→145, 21 of 25, one-time upfront cost, cmin 25 min, 9 empty-seed cases | Confirmed | Two corrections below |
| 12 | SkillsBench +16.2, 16 of 84 negative, self-generated about 0, 2–3 modules | Version-dependent | Below |
| 13 | Copilot 90 days (7–180), 83→90%, p<0.00001 | Confirmed (docs + blog) | The blog does not "explicitly reject" offline curation; it says it "started by exploring a simpler approach" |

Herrera corrections:
- The 21 of 25 refers to the provided (PROV) corpus overall. The "found with no mutation via regression files" point covers only php-exif's 3 bugs, plus freetype2 and libpng in FTS.
- The reports omit that the paper says "the empty seed should never be used" in industrial-scale campaigns. It recommends only a short extra campaign for shallow bugs.

SkillsBench: the figures are true for v1–v3 (Feb–Mar 2026: 86 tasks, 7 configs). The current v4 (14 Jun 2026) says +16.6 pp, 87 tasks, 18 configs, and no longer mentions self-generated skills or the 16/84 figure. The reports must cite "v1–v3" or drop "self-generated ≈ 0" as a headline. Both reports lean on it for "bad dreams" and "never let the cheap model dream for itself".

### C. Verdict on the CompFly budget rule

**Defensible** (qualitative, well supported):
- The L0 raw archive, L1 minimized regression corpus and L2 gated library structure.
- Keeping raw logs and writing each dream to a new store.
- A memory-free control arm.
- Triggers on a plateau or on drift.
- Strong writer with a cheap executor.
- Expiry of unused items.
- Reporting replayed and newly found failures separately.
- Batch or idle-time dreams.

**Guesses presented as numbers:**
- **"5% dream, 15% cold start."** The anchors range from 0.16% (Fuzz4All prompt distillation, a different operation) to about 3,400% (DAEDALUS cold build ≈ 34 runs), and the rule's own best evidence lies outside its range. 5% is a choice, not a derived figure.
- **"≥10 / ≥30 cycles."** The break-evens it borrows are counted in tasks. A CompFly cycle is a full eval run of many tasks, so the units do not match and the threshold is probably far too conservative. Break-even also depended on caching the study as a prefix (gap 9).
- **The 60 / 25–30 / 10 split is mis-anchored.**
  - AFL++ explore and exploit are power schedules over the same queue; both use the corpus. They are not "memory vs no memory".
  - Herrera says never use the empty seed at industrial scale.
  - The exploration share is better grounded in diversity-collapse evidence: CRT, Rainbow, AutoDAN-Turbo's plateau at 3,000 iterations, AgentVigil's negative transfer. Even so, no source gives a percentage.
- **"≥95% re-find", "≥20 new failures", "explore 40–50% vs hardened targets".** These have no source and no power analysis behind them (gap 8).
- **Gate (b), "not lower novel failures per dollar".** This requires a definition of novelty (root-cause dedupe) and judge cost, which goes unbudgeted even though the enterprise notes say a judge can cost more than the agent. Reusing one held-out slice every cycle overfits it (gap 5).

**Missing safeguards:**
- An adaptive, memory-free attacker to validate the derived runtime rules (gap 5).
- A defense against the target poisoning the generator's memory (MINJA).
- A test-time-budget floor for the cheap executor, since a low budget is when it copies bad memory (71% vs 7%, gap 1).

### D. Claims in the reports I think are wrong or overstated

1. Treating "self-generated skills ≈ 0" (SkillsBench) as current: it was removed in v4.
2. "Dreaming beats search" framing: the reports' own key paper shows matched-size retrieval ≥ study on 2 of 3 benchmarks (gap 1). Q1's "procedure steers search" hypothesis should be framed as a test against that.
3. The hybrid-mechanism report says no paper ties corrupted memory to test-time compute (its "bad dreams" sections cite none). 2612.00191 F.2 does exactly that.
4. Copilot "explicitly rejected offline curation" overstates the blog.
5. The AFL++ and Herrera citations used for the "explore with no memory" share (section C).
6. Q2 is not answered as asked. Neither report gives a use-case × harness × model table with numbers. Only a formula (P/n + T*) and anecdotes exist. The honest answer is "no source measures it; here is the break-even formula and the experiment to run", which section 5 half-says but the percentages obscure.

Files reviewed (none edited): /home/csgrad/vbork001/frontiermemory-experiment-20261024/docs/blog/research/hybrid-mechanism.md and /home/csgrad/vbork001/frontiermemory-experiment-20261024/docs/blog/research/budget-split.md, plus the six context files.