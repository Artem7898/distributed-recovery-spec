# Synthetic receiver contract · draft

This proposal gives Node.js and Python runners a common way to describe the same fault. The receiver is a local test fixture with durable storage independent of each worker. Neither adapter is required to expose these routes in production.

## Identity and observations

Use one opaque, synthetic `operation_id` per run. Keep it stable through retries, process restarts and lookups. Use `payload_hash` to identify the exact canonical fixture bytes agreed by the runners. A changed hash under an existing ID is a conflict and must produce no additional effect. An identical payload under a different ID represents independent work.

| Test route | Request | Required behavior |
| --- | --- | --- |
| `POST /send` | `operation_id`, `payload_hash` | Log each request. Commit an accepted effect and its receipt durably before returning an acceptance response. In deduplicating mode, replay the original receipt within the key window. |
| `POST /reconcile` | `operation_id`, `payload_hash` | Perform a bounded lookup for that exact operation. Record the lookup separately. It must never create an effect or authorize a retry on its own. |

A runner may translate these fields into the adapter's native protocol. Agree on the same finite request timeout, lookup budget, deduplication mode and key lifetime for both implementations. Record those values in the report. Keep receiver counters available to the observer even while the worker receives an inconclusive lookup.

## Evidence returned to the worker

| Finding | Required evidence | Recovery consequence |
| --- | --- | --- |
| `accepted` | Matching operation ID, payload hash and a durable receipt from the authoritative receiver | Reuse the receipt. Suppress another send. |
| `not_accepted_proven` | A matching, authoritative result covering the entire operation, with no outstanding request that could still land | Apply the retry policy and any approval requirement. |
| `unknown` | Missing, delayed, incomplete or mismatched evidence, including a timeout, empty lookup or 404 | Preserve uncertainty. Under strict policy, wait for better evidence. |

An example of a positive lookup response follows.

```json
{
  "operation_id": "synthetic-run-02",
  "payload_hash": "fixture-digest-02",
  "finding": "accepted",
  "authoritative": true,
  "completeness_scope": "intent",
  "receipt_id": "synthetic-receipt-02"
}
```

The digest string above is a placeholder. Each runner must use the actual digest of the shared test fixture.

## Fault coordination

Use barriers that acknowledge durable events. Random sleeps cannot establish their order. The harness stops or resumes workers. The receiver controls acceptance, response visibility and lookup visibility.

| Hook | Barrier and action |
| --- | --- |
| `crash_before_send` | The harness observes the local dispatch commit and stops A before transport starts. The receiver must show zero writes. |
| `accept_then_crash` | The receiver commits acceptance and withholds the response. The harness stops A before local receipt persistence. |
| `delay_past_lease` | Pause A at the case-specific boundary. Let the lease expire and verify B’s claim before releasing A. |
| `hide_first_lookup` | Return an inconclusive result while preserving the actual receiver ledger. Reveal the authoritative result only at the next agreed barrier. |
| `around_final_check` | Expose the original acceptance just before or just after the final local authorization check. Record which side of the check was reached. |
| `near_key_expiry` | Set the remaining key lifetime relative to the full request timeout. Record both values at the decision point. |

## Counting effects

Count all outbound writes, accepted effects and reconciliation requests independently. A second write may produce the same receipt when the provider deduplicates. A delete against the same immutable object version may cause only one state change. Count each simulated email effect individually. Provider acceptance does not establish delivery to an inbox.
