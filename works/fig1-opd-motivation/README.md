# fig1-opd-motivation

Two design drafts for a different paper ("When Stronger Teachers Yield Weaker Students", on-policy
distillation). Kept together because they show the skeleton changing with the claim — the point of
`figure-design` Step 0.

| Draft | Skeleton | Why |
|---|---|---|
| `fig1_planA_v1.pdf` | SID prefix tree, two leaks marked on the tree | faithful to the mechanism, but the headline ("stronger teacher -> weaker student") was not visible at a glance |
| `fig1_planB_v1.pdf` | left: ranking-flip bars; right: a pipe narrowing at two gates | leads with the surprise, then explains it |

Both use a restrained style (Times, the paper's own blue/orange coding), not the cartoon style, because the
surrounding figures are matplotlib plots.

## Numbers used (all from the paper, none invented)

- teacher gap +0.96, student gap -0.893 (macro L3 HR@50 at 13k updates)
- target-prefix reachability 100% -> 4.70% -> 0.36% (L1 -> L2 -> L3)
- teacher-only mass at L3: 18.6%
- full recipe: full-SID HR@50 7.770% -> 9.572% (+23.2% relative)

Bar heights and the teacher-distribution bars are schematic and labelled as such.

## Status

Draft, reviewed as "better, but the left half is sparse and the layout is not final". Not yet in the paper.
