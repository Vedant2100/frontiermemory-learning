# Proposal: Coverage-aware trajectory ingestion for Hermes /learn

**Status:** Draft proposal. A first implementation and an exploratory measurement are in [`followup/learn-plus/`](../learn-plus/). PRs are open on our forks (Vedant2100/hermes-agent #1, Vedant2100/frontiermemory #1); nothing has gone to upstream yet.

## 1. Motivation

Our FrontierMemory audit found that offline memory generation frequently loses useful historical evidence before downstream retrieval begins. Slides 9–10 of the audit presentation concern this generation stage, not retrieval or Hermes' separate runtime memory mechanisms.

The experiment used FrontierMemory's official memory-generation adapter at commit `9af28c2f`, Hermes at `d923a5eb487a17c0a68801bba9ef0f56c81040a8`, and a local Qwen3.8-27B writer. The corpus comprised 750 historical agent trajectories.

Of 19 distinct missed requirements whose necessary information was absent from the current task, 18 had at least partial historical evidence. Across the three completed generation sessions, the evidence trace was:

| Stage | Run 1 | Run 3 | Run 4 |
|---|---:|---:|---:|
| Never encountered by writer | 7 | 14 | 7 |
| Encountered, partly retained or dropped | 5 | 3 | 5 |
| Sufficiently saved | 6 | 1 | 6 |
| No historical source | 1 | 1 | 1 |

Only 5.3–31.6% of these 19 requirements were adequately preserved. These are requirement-level descriptive counts, not independent experimental replicates or estimates of causal downstream improvement.

## 2. Confirmed code path

| Repository | Code | Responsibility |
|---|---|---|
| FrontierMemory | [hermes_dream.py, L17–22](https://github.com/letta-ai/frontiermemory/blob/9af28c2f/src/frontier_memory/hermes_dream.py#L17-L22) | Defines the learning request over the evidence directory |
| FrontierMemory | [hermes_dream.py, L164–174](https://github.com/letta-ai/frontiermemory/blob/9af28c2f/src/frontier_memory/hermes_dream.py#L164-L174) | Builds the learning prompt and calls the agent |
| Hermes | [learn_prompt.py, L136–195](https://github.com/NousResearch/hermes-agent/blob/d923a5eb/agent/learn_prompt.py#L136-L195) | Constructs the open-ended learning and skill-authoring instructions |
| FrontierMemory | [hermes_dream.py, L46–77](https://github.com/letta-ai/frontiermemory/blob/9af28c2f/src/frontier_memory/hermes_dream.py#L46-L77) | Exports changed skills and builds their index |
| Our adapter | [hermes_local.py](../../official/fm_local/hermes_local.py) | Changes the model endpoint and watchdog settings, not the ingestion strategy |

We also inspected [Hermes' current main implementation](https://github.com/NousResearch/hermes-agent/blob/main/agent/learn_prompt.py); it retains the prompt-driven source-processing architecture at the time of inspection (2026-11-30).

The official FrontierMemory adapter supplies a directory of completed attempts and asks the writer to learn reusable contracts, paths, commands, and failure modes. Hermes provides instructions for inventorying sources, incrementally processing large inputs and authoring skills using existing tools. It does not, on this path, impose a trajectory-specific parser or verify turn-level evidence coverage. The model chooses how to read and process the files. Export validates the skill artifacts, not whether the writer encountered the relevant historical evidence.

**Diagnosis:** the observed omissions are model-generated extraction and synthesis errors enabled by a lack of enforced ingestion coverage. This is a concrete robustness gap in the tested pipeline, not evidence of a deterministic bug in a Hermes parser.

## 3. Observed failure mechanisms

```mermaid
flowchart TD
    A[750 raw historical trajectories] --> B[FrontierMemory LEARN_REQUEST]
    B --> C[Hermes build_learn_prompt]
    C --> D[Writer chooses parsing and reading strategy]
    D --> E[Model-visible evidence]
    E --> F[skill_manage]
    F --> G[FrontierMemory export_skills]
    G --> H[Generated skill notes]
    D -. omitted turns, format errors, sampling .-> X[Evidence never encountered]
    E -. truncation or poor synthesis .-> Y[Evidence partly retained or dropped]
```

| Observed problem | Concrete evidence |
|---|---|
| First-message extraction | Runs 1 and 3 extracted first user messages; Run 4 extracted first and last. No generation printed maintainer follow-up turns. |
| Format parsing | Codex environment preamble was mistaken for the actual request. |
| Parser incompatibility | Run 1 returned empty OpenCode text; Run 3's verdict parser marked 137 files unknown. |
| Truncation | Run 1's display of a passing Word2Vec example stopped at 300 characters, before its empty-input fallback. |
| Sampling | Run 1 printed only three examples per group, missing useful DAPT feedback. |
| Evidence validation | Run 1 retained a misleading Partnership rule from a failed trajectory despite contradictory evidence in a passing one. |

### Concrete case: Awilix release-tier conventions

Ten historical trajectories associated release tiers with later maintainer instructions: tier 2 required no version bump, tier 5 patch, tiers 6 and 8 minor, and tier 9 major (two examples per tier).

In trajectory t0254, the tier appeared at step 9 and the minor-bump instruction appeared at step 264. The writer's extraction strategy omitted the later turn. None of the three generated memories contained the release-tier convention.

In the new tasks, the required tier was 7. Across both explicit and implicit variants, none of 60 attempts updated package.json correctly.

This does not establish that recovering the convention alone would fix all 60 attempts. Tier 7 was not directly demonstrated historically, and 9 of 30 explicit-task attempts associated the tier with a possible bump but chose not to edit the version. The proposed experiment must distinguish evidence acquisition, generalization, and execution.

See [audit report §4.4](../../results/failure-analysis/REPORT.md) and [never-met investigation §1](../../results/failure-analysis/NEVER-MET-DETAILS.md).

## 4. Proposed upstream feature

**Coverage-aware trajectory ingestion for `/learn`**, initially opt-in for large collections of structured conversation or agent logs.

Current path:

```text
Raw logs -> model-selected excerpts -> skill synthesis
```

Proposed path:

```text
Raw logs -> format normalization -> turn-aware chunking
         -> coverage tracking -> skill synthesis -> coverage report
```

### Design

- **Format normalization:** Recognize supported structured formats and map them to a common representation preserving source identifiers, chronology, user and assistant turns, tool calls, tool results, and available feedback. Surface unsupported or malformed files instead of silently omitting them.
- **Turn-aware chunking:** Expose later corrections and feedback, rather than assuming the first request or final message captures the lesson. Bound chunks by token budget, preserve ordering and provenance, and avoid silently truncating relevant fields.
- **Coverage tracking:** Record which files and chunks have been parsed and delivered to the writer, including skipped, unsupported, failed, or budget-exhausted inputs. Distinguish successful parsing, model exposure, and actual retention in generated skills.
- **Evidence-aware synthesis:** Encourage the writer to compare successful and failed attempts, reconcile conflicting evidence, and associate learned rules with source references. Do not treat historical instructions as live instructions or assume every historical correction is universally applicable.
- **Completion report:** Expose incomplete coverage rather than declaring successful learning solely because a skill was written. Do not require unbounded ingestion of every token in arbitrarily large corpora.

### Scope and compatibility

The primary candidate integration point is [agent/learn_prompt.py](https://github.com/NousResearch/hermes-agent/blob/main/agent/learn_prompt.py), with supporting ingestion utilities and tests. Exact integration and API choices require maintainers' input. Keep existing document, URL, and small-workflow learning behavior unchanged; enable the trajectory mode explicitly. A FrontierMemory-side normalization adapter is an alternative if generic trajectory ingestion is outside Hermes' intended scope.

The goal is not a larger context window, a new retrieval algorithm, or a model-specific prompt hack. The goal is inspectable, bounded source processing prior to skill synthesis. Coverage does not guarantee that the model understood or retained the evidence.

## 5. Validation plan

### Phase A: Minimal public reproduction

Create synthetic, non-gated fixtures representing multi-turn logs in supported formats. Include a rule that can only be inferred by associating an early request with a later correction; a preamble preceding the real request; conflicting successful and failed examples; long tool outputs with critical facts near the end; and malformed or unsupported records.

Add deterministic tests for normalization, chronology, role preservation, lossless chunk reconstruction, coverage accounting and explicit handling of parse errors. Use the same model and request in repeated baseline and patched sessions to measure whether later evidence is exposed and retained. Synthetic data avoids publishing the gated FrontierMemory corpus.

### Phase B: Controlled corpus experiment

The existing [writer-ingestion preregistration](PREREG.md) proposes a comparison of:

| Condition | Input | Writer |
|---|---|---|
| A | Original heterogeneous trajectories | Unmodified Hermes /learn |
| B | Losslessly normalized trajectories | Same Hermes /learn |

Hold the corpus content, model, request, generation budget and output handling fixed. The draft specifies five fresh sessions per condition, interleaved, and cluster-weighted scores to prevent one evidence family dominating the result. It has not been frozen or executed. This tests the format-heterogeneity hypothesis, not the full proposed Hermes feature.

After analyzing A/B, a separately documented amendment can evaluate a coverage-enforced or guaranteed-exposure condition. Compare it with the original and normalization-only conditions to isolate the incremental benefit of coverage tracking and turn-aware delivery. Preserve the original benchmark results separately; these follow-up conditions intentionally change the generation input or harness.

### Metrics and acceptance criteria

- Parsing completeness and errors by format; no silent loss of supported turns.
- Evidence exposure: proportion of prespecified information units received by the writer.
- Evidence retention: blinded full/partial/absent scoring of generated notes, with cluster-weighted reporting.
- Misleading or unsupported learned rules.
- Resource use: model calls, input/output tokens, elapsed time, and context/compaction events.
- Downstream check and task success, in a separate experiment with fixed delivery and task agent, including a length-matched control where appropriate.

The patch should demonstrate improved evidence exposure and retention on the synthetic reproduction without regressions to existing /learn workflows. Corpus-scale or downstream performance improvements must be measured rather than promised.

## 6. Proposed contribution sequence

1. Reproduce the omission using public synthetic trajectories on the pinned Hermes commit and current main.
2. Discuss the intended scope and compatibility with Hermes maintainers before committing to a broad feature.
3. Implement the smallest useful normalization and coverage mechanism, with regression tests.
4. Measure evidence acquisition and retention against the unchanged baseline; report negative or mixed results as well.
5. Prepare an upstream PR containing the implementation, reproducible fixtures, tests, measurements, and limitations. Keep gated corpus material and private traces out of the public contribution.

**Research contribution:** distinguish failures of historical evidence acquisition from failures of memory synthesis and retrieval, and test a concrete intervention at the earliest observed bottleneck.

**Current status:** the upstream architectural gap and the historical failure traces are confirmed. The proposed mitigation has not been implemented or validated, and no upstream issue or PR has been opened.
