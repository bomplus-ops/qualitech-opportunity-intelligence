# Decision Contract (Governed Vocabulary)

Every internal capability and every rendered output must use these terms exactly — no synonyms,
no free-text substitutes.

| Field | Allowed values |
|---|---|
| Evidence | `CONFIRMED`, `TBC`, `ASSUMPTION`, `PROXY` |
| Gate | `PASS`, `HOLD`, `BLOCKED` |
| Score tier | `HOT_PURSUE`, `REVIEW`, `WATCH`, `ARCHIVE` |
| Effective recommendation | `HOT_PURSUE`, `REVIEW`, `WATCH`, `ARCHIVE`, `HOLD`, `BLOCKED` |
| A1 action | `A1_PREPARED`, `AVAILABLE_ON_REQUEST`, `NONE` |
| Formal bid decision | `null` at A0; `GO`, `CONDITIONAL_GO`, `NO_GO` only inside governed A1–A7 |
| Coverage | `FULL`, `PARTIAL` |
| External delivery | disabled by default |

## Score thresholds (current governed configuration)

`HOT_PURSUE` ≥ 75, `REVIEW` ≥ 60, `WATCH` ≥ 45, else `ARCHIVE`. These live in
`scripts/score_opportunity.py`'s config block, not hardcoded inline in prose — change the config,
not this document, if the governed thresholds change, and update both together.

## Field separation (never collapse these three into one value)

- `score_tier` — output of the deterministic scoring engine alone. Kept for audit traceability.
  Never shown as the headline recommendation on its own.
- `hard_gate_status` — worst (most restrictive) status across the five gates: `BLOCKED` >
  `HOLD` > `PASS`.
- `effective_recommendation` — the only field shown prominently to the user. Computed as:
  - if `hard_gate_status == BLOCKED` → `BLOCKED`
  - elif `hard_gate_status == HOLD` → `HOLD`
  - else → `score_tier`

## A1 handoff rule

`a1_action` may be `A1_PREPARED` **only** when `hard_gate_status == PASS` **and**
`score_tier == HOT_PURSUE`. Every other combination is `NONE` or, if a human explicitly
requests a pack despite lower priority, `AVAILABLE_ON_REQUEST` — never `A1_PREPARED` automatically.

`bid_decision` is `null` until the governed A1–A7 Tender Control Tower sets it. This skill must
never write `GO`, `CONDITIONAL_GO`, or `NO_GO` into that field under any circumstance — that
value is owned entirely by the downstream governed process.

## Ambiguity handling example (governed precedent)

Explicit satellite/GNSS/geodetic platform-deformation monitoring work is a known capability gap
under the current baseline and gates to `BLOCKED` when the method is explicitly stated. The bare
phrase "deformation survey" alone, with no method specified, is **not** sufficient to conclude
either way — it gates to `HOLD` pending method confirmation, not `BLOCKED` and not `PASS`. This is
the canonical example `qualitech_taxonomy_matcher` and `feedback_to_rule_learning_curator` must
follow: the decisive factor is the stated work *method*, never a keyword match alone.
