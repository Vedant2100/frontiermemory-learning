fix(delegation): run a batch on local endpoints one child at a time by default

Built on hermes-agent `61898f28` (the fork's main on 2026-12-06). The audit ran Hermes `d923a5eb`.

## What this changes

A delegation batch runs up to `delegation.max_concurrent_children` children at once, and the default is 10. Many local setups serve one request at a time, for example Ollama with `OLLAMA_NUM_PARALLEL=1`, as in our runs. The extra children wait in the server's queue, their first-byte watchdogs fire, and they retry.

With this change, `spawn.py` picks the worker count per batch. If the user has not set `max_concurrent_children` and every runnable route's `base_url` is local according to `is_local_endpoint`, the batch runs one child at a time. Otherwise nothing changes. The batch size limit stays the same, and an explicit setting always wins.

## Why

We ran `/learn` against a local 27B model (Ollama, one slot, 900 s first-byte timeout). In one session the writer started 7 subagents, hit 127 first-byte timeouts over 254 API calls and ran out its 6-hour limit. In another it made 3 delegate calls, hit 24 timeouts and also ran out of time.

The stall depends on timing. In a later session the writer delegated 5 tasks in one call and all 5 finished. On a one-slot server, running children one at a time loses no throughput, because the server handles one request at a time anyway.

## Tests

`tests/agent/test_local_endpoint_delegation.py` adds 5 tests:
- all-local routes run one child at a time
- remote routes keep the default
- mixed local and remote routes keep the default
- an explicit setting wins on local routes
- a route with no base URL is not treated as local

The delegation test suite passes with these included (101 tests).

## Not included

This doesn't detect a server that is local but configured for parallel requests. Users with one can set `delegation.max_concurrent_children`.
