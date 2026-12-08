Title: fix(delegation): run a batch on local endpoints one child at a time by default
Branch: Vedant2100/hermes-agent fix/local-endpoint-delegation-serial (built on 61898f28)

## What does this PR do?

A delegation batch runs up to `delegation.max_concurrent_children` children at once, 10 by default. A local server set up for one request at a time, such as Ollama with `OLLAMA_NUM_PARALLEL=1`, queues the extra children. Their first-byte timeouts fire while they wait, and they retry.

With this change, `agent/subagents/spawn.py` picks the number of workers for each batch. If the user hasn't set `max_concurrent_children` and every runnable route's `base_url` is local according to `is_local_endpoint`, the batch runs one child at a time. Otherwise nothing changes. The batch size limit stays the same, and an explicit setting always wins. On a one-slot server this loses no throughput, because the server handles one request at a time anyway.

We found this running `/learn` against a local Qwen 27B model on Ollama (one slot, 900 s first-byte timeout) in a study of the FrontierMemory benchmark. In one writer session the model started 7 subagents, hit 127 first-byte timeouts over 254 API calls and ran out its 6-hour limit. In another it made 3 delegate calls, hit 24 timeouts and also ran out of time. The stall depends on timing: in a later session the writer delegated 5 tasks in one call and all 5 finished.

## Related Issue

None found. Searched issues and PRs for local delegation, concurrency and Ollama.

## Type of Change

- [x] 🐛 Bug fix (non-breaking change that fixes an issue)

## Changes Made

- `agent/subagents/spawn.py`: new `_parallel_children(runnable, max_children)`, passed to `_Batch` as its worker count.
- `tests/agent/test_local_endpoint_delegation.py`: 5 tests.
  - all-local routes run one child at a time
  - remote routes keep the default
  - mixed local and remote routes keep the default
  - an explicit setting wins on local routes
  - a route with no base URL is not treated as local

## How to Test

1. `scripts/run_tests.sh tests/agent/test_local_endpoint_delegation.py tests/agent/subagents`. On our machine this gives 251 passed.
2. Manual check. We have not run these steps ourselves: start Ollama with `OLLAMA_NUM_PARALLEL=1`, point Hermes at it, and ask for a task that delegates three subtasks. Before the patch the server log shows three requests queued at once. After it, the requests arrive one after another.
3. With `delegation.max_concurrent_children: 3` set, the batch runs three at once again.

## Checklist

### Code

- [x] I've read the Contributing Guide
- [x] My commit messages follow Conventional Commits
- [x] I searched for existing PRs to make sure this isn't a duplicate
- [x] My PR contains only changes related to this fix
- [x] I've run `just test` on the tests for the code I changed (`scripts/run_tests.sh`, 251 passed)
- [x] `just check` passes (`python scripts/check`, 24 checks ok)
- [x] I've added tests for my changes
- [x] I've tested on my platform: Linux (RHEL 8), Python 3.14.9

### Documentation & Housekeeping

- [x] Documentation: N/A. The behaviour of the existing `delegation.max_concurrent_children` key is unchanged when it is set.
- [x] `cli-config.yaml.example`: N/A, no new keys.
- [x] `CONTRIBUTING.md` / `AGENTS.md`: N/A.

## Not included

A local server set up for parallel requests is still treated as one-slot. Users with one can set `delegation.max_concurrent_children`.

## Run check

We ran the stock FrontierMemory `/learn` driver on Hermes d923a5eb with this patch, against a local Ollama server with one request slot. The writer delegated to 5 subagents. All 5 completed, their run times (975 to 1,402 seconds) add up to the batch total (5,852 seconds), so they ran one at a time, and no request hit a first-byte timeout.
