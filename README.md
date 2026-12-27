# Distributed Recovery Spec

What can a replacement worker safely do when a provider may have accepted a request, but the first worker died before saving the receipt?

This repository defines six crash-recovery and lease-handoff scenarios for [AegisCBT](https://github.com/harmanrathi2008-wq/AegisCBT) (Node.js) and [AI Agents Platform](https://github.com/Artem7898/ai-agents-platform) (Python). The scenarios describe observable behavior so other implementations can use them too.

**Status · Discussion draft.** The [original six-case matrix](spec/guarantee-matrix.md) links to existing project tests at pinned revisions. A joint run is still pending. The proposed protocol and reporting format are open for review.

## Start with cases 01 and 02

In both cases worker B finds an expired lease, a durable `DISPATCHING` record and no receipt. Only the receiver knows whether it accepted a request. Give B the same inconclusive first lookup in both runs and check that it waits.

| Case | Failure boundary | Check at the receiver and in the durable store |
| --- | --- | --- |
| [01](scenarios/01-before-send.json) | A dies before the first send | Zero writes until proven non-acceptance and any required approval. Then allow one write. |
| [02](scenarios/02-accepted-no-receipt.json) | A dies after acceptance but before saving a receipt | Recover the original receipt. One write and one accepted effect across both workers. |
| [03](scenarios/03-receipt-survives.json) | A loses the lease after a receipt survives | B uses the durable receipt and completes once without another write. |
| [04](scenarios/04-stale-owner.json) | A resumes after B takes ownership | Reject A’s renewal and commit. B keeps ownership. |
| [05](scenarios/05-final-check.json) | Acceptance becomes visible on either side of the last local check | Measure outbound requests and accepted effects separately with receiver deduplication on and off. |
| [06](scenarios/06-window-expiry.json) | The provider’s key retention window is nearly over | Block the retry when the remaining time cannot cover the request. |

## Compare two implementations

1. Read the [guarantee matrix](spec/guarantee-matrix.md) and the [draft receiver contract](spec/receiver-contract.md). Agree on the fault boundary, storage backend and provider capabilities before collecting results.
2. Run each implementation in its own test environment. Give every run a fresh operation key and retain it for the entire recovery. Keep the receiver’s durable log independent of the worker.
3. Use the [report template](evidence/result-template.json) and [evidence guide](evidence/README.md). Exchange sanitized traces for 01 and 02 first. Record uncertainty and unsupported cases explicitly.

The first comparison should answer a concrete question. Can both implementations wait on identical local evidence and later take different actions when the receiver reveals the truth?

## Check this repository

From the repository root, run the optional, dependency-free check with Python 3.10 or later.

```sh
python3 scripts/check_spec.py
```

It checks the scenario catalog, internal links and blank report template. Runtime tests live in the implementing projects. A successful catalog check says nothing about either worker's recovery guarantees.

See [Contributing](CONTRIBUTING.md) for the review process. Keep all public examples synthetic.
