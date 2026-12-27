# AegisCBT × AI Agents Platform
## Crash recovery and lease handoff

**Discussion draft · 26 December 2026**  
AegisCBT [d772f433](https://github.com/harmanrathi2008-wq/AegisCBT/commit/d772f4336a7794dd33549d1f8362d8bd236109f8) · AI Agents Platform [d40637d9](https://github.com/Artem7898/ai-agents-platform/commit/d40637d9c2f61e53488ecea3736cee3581343dd0)

The first comparison asks what a fresh worker can safely do when a provider may already have accepted a request. These are proposed shared tests. The links identify existing coverage in each project. No joint run has been performed.

### Start with two indistinguishable local records

Use a synthetic receiver that keeps its own durable request log. Commit the same kind of dispatch record before the network call in both runs. Use a fresh operation key for each run and keep that key stable through recovery.

1. **Before send.** Stop worker A after it commits `DISPATCHING`, before the receiver sees any request.
2. **After acceptance.** Let the receiver commit the effect. Stop A before it saves a receipt. Withhold the first lookup result.

In both runs, start B in a new process after the lease expires. B sees an expired dispatch without a receipt. Under a strict policy, both cases stay unresolved until reliable evidence arrives. An empty lookup alone cannot authorize another send. Then reveal the evidence. In the first run, provide authoritative proof of non-acceptance and any required approval. In the second, return the original receipt.

### Proposed guarantee matrix

| Case | What happens | What to check | Evidence to compare |
| --- | --- | --- | --- |
| 01 | A dies before sending | Zero sends while evidence is missing. After confirmed non-acceptance and approval, permit one send. | AI Agents [reviewed retry](https://github.com/Artem7898/ai-agents-platform/blob/d40637d9c2f61e53488ecea3736cee3581343dd0/tests/integration/test_side_effects_crash.py#L532-L555) covers the decision. Add the exact pre-send kill to both. |
| 02 | A dies after acceptance, before recording a receipt | Strict policy keeps the original key, looks up the result and recovers the original receipt. One send, one accepted effect. | AI Agents [SIGKILL test](https://github.com/Artem7898/ai-agents-platform/blob/d40637d9c2f61e53488ecea3736cee3581343dd0/tests/integration/test_side_effects_crash.py#L418-L439) and [delayed lookup](https://github.com/Artem7898/ai-agents-platform/blob/d40637d9c2f61e53488ecea3736cee3581343dd0/tests/integration/test_side_effects_crash.py#L477-L512). Repeat with the planned persistent AegisCBT adapter. |
| 03 | A loses the lease after success and a receipt survives | A cannot finish the local work. B reuses the receipt, skips the external call and finishes once. | AegisCBT [test 4](https://github.com/harmanrathi2008-wq/AegisCBT/blob/d772f4336a7794dd33549d1f8362d8bd236109f8/tests/worker-lease-outbox-and-consent.test.js#L378-L478) and [test 5](https://github.com/harmanrathi2008-wq/AegisCBT/blob/d772f4336a7794dd33549d1f8362d8bd236109f8/tests/worker-lease-outbox-and-consent.test.js#L480-L582) use a shared in-memory store. Repeat with a freshly started B. |
| 04 | A resumes after B takes ownership | Reject A’s stale renewal and local commit. Preserve B’s ownership and record zero stale commits. | AegisCBT [renewal](https://github.com/harmanrathi2008-wq/AegisCBT/blob/d772f4336a7794dd33549d1f8362d8bd236109f8/tests/worker-lease-outbox-and-consent.test.js#L166-L249) and [takeover](https://github.com/harmanrathi2008-wq/AegisCBT/blob/d772f4336a7794dd33549d1f8362d8bd236109f8/tests/worker-lease-outbox-and-consent.test.js#L318-L348). AI Agents [expired owner](https://github.com/Artem7898/ai-agents-platform/blob/d40637d9c2f61e53488ecea3736cee3581343dd0/tests/integration/test_side_effect_services.py#L200-L213). |
| 05 | Acceptance arrives just before or after the last local check for an authorized retry | Before the check, suppress the second send. After the check, a second request may reach the receiver. Count the effects with deduplication on and off. | AI Agents [paired timing tests](https://github.com/Artem7898/ai-agents-platform/blob/d40637d9c2f61e53488ecea3736cee3581343dd0/tests/integration/test_side_effect_worker.py#L185-L270) and [duplicate-detection control](https://github.com/Artem7898/ai-agents-platform/blob/d40637d9c2f61e53488ecea3736cee3581343dd0/tests/integration/test_side_effects_crash.py#L572-L599). Run the same pair against both adapters. |
| 06 | The receiver’s idempotency window is almost over | When the remaining window cannot cover the request, hold the retry. Verify that the receiver saw no new send. | AI Agents [expiry test](https://github.com/Artem7898/ai-agents-platform/blob/d40637d9c2f61e53488ecea3736cee3581343dd0/tests/integration/test_side_effect_worker.py#L284-L318). Apply only to providers with a bounded key lifetime. |

### What to record

For each case, capture the revision, storage backend, policy, failure point, logical operation ID, number of outbound writes, lookups, distinct accepted effects, stale commits, final state and evidence supporting that state. Count effects at the receiver independently of client logs. Keep delayed acceptance and temporary absence distinct from authoritative rejection.

For a cleanup operation, distinguish repeated delete requests from distinct changes to the target. Use an immutable object version or a synthetic equivalent so that both attempts refer to the same object. For an email-like operation, count each simulated delivery. Do not infer delivery from acceptance.

**First comparison to exchange** — a short trace for cases 01 and 02 from each implementation, with one line per state change and no real user data.
