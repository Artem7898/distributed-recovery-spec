# Reporting a recovery run

Copy [result-template.json](result-template.json) outside this directory for each measured run. Fill in the exact implementation revision, case ID, variant, policy, backend and fault boundary. The blank template contains no observations.

For a reviewed submission, use `evidence/<implementation>/<revision>/<case-id>/<run-id>/` with `result.json` and a sanitized `trace.jsonl`. Use synthetic IDs. Keep raw logs and production data out of this public repository.

## Six comparison fields

| Field | Source |
| --- | --- |
| `outbound_writes` | Receiver request ledger, counting each write including duplicates |
| `distinct_accepted_effects` | Independent receiver effect ledger |
| `reconciliation_attempts` | Receiver lookup log |
| `rejected_stale_worker_commits` | Local commit attempts rejected because ownership changed |
| `final_durable_state` | A fresh read of the authoritative application store after recovery |
| `provider_dependent_guarantees` | Explicit assumptions about deduplication, key lifetime and authoritative lookup coverage |

Record successful stale commits separately. In case 04, assert that the stale commit was attempted and rejected, that the stale renewal failed and that zero stale commits succeeded. An unattempted stale write proves nothing.

Use integers for observed counts, including zero. Use `null` when a measurement is unavailable and explain why under `limitations`. Describe what each system calls its final state. Keep a provider receipt distinct from a local checkpoint.

## Trace format

Write one JSON object per event in harness observation order. Include `seq`, `source`, `operation_id`, `event` and `state`. Add a synthetic `receipt_id` or an evidence reference when available. The sequence describes the observer’s order. Avoid inferring causality from clocks on different machines.

For cases 01 and 02, show the dispatch commit, the fault, the replacement worker’s first read, the inconclusive lookup, the later authoritative evidence and the final decision. Highlight how many writes occurred before new evidence arrived.
