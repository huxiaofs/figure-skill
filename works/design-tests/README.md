# design-tests

Two transfer tests for `figure-design`: same kit, deliberately different claims.

| File | Claim | Skeleton |
|---|---|---|
| `transfer_test_rag.*` | a RAG model keeps answering from parametric memory when the retrieved document contradicts it | paired rows (intervention) |
| `transfer_test_loop.*` | self-training amplifies its own confident mistakes | loop of 4 nodes, evidence inside the ring |

`transfer_test_rag` is what "reuse the same skeleton for everything" looks like: content changed, structure did
not. `transfer_test_loop` exists to check the opposite — that the skeleton can follow the claim.

Both are illustrative only: the facts (Paris/Lyon; per-round error shares) are invented to exercise the layout.
