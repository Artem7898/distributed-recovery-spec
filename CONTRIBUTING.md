# Contributing

Start with a small change that another implementation can reproduce. Use a branch and a pull request. Explain what a second worker can read after the fault, what the receiver can prove and which observation would disprove the proposed guarantee.

- Keep case IDs stable. Add a variant when timing or a provider capability changes the expected behavior.
- Keep the dated [matrix](spec/guarantee-matrix.md) as a historical baseline. Discuss material revisions in a pull request and link the revised expectations to the affected JSON cases.
- Record the implementation commit, storage backend, policy and receiver settings for every result. Distinguish a shared in-memory fixture from a fresh process backed by durable storage.
- Separate a proposed test from a measured result. Include failures, skipped cases and missing evidence alongside successes.
- Use synthetic keys, object versions and recipients. Remove credentials, raw requests, personal data and internal hostnames before sharing traces.

For a first contribution, review cases 01 and 02 together. Check that worker B cannot distinguish the two histories before the receiver reveals its evidence.
