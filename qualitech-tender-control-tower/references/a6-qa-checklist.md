# A6 Independent QA Checklist

Each check below returns zero or more findings. A finding is `{check, severity, owning_stage,
detail}`. A6 never edits another stage's output to fix a finding — it only reports.

1. **Quantity consistency** — every quantity priced in A3's cost build-up must match the
   corresponding quantity claimed in A4's compliance matrix (e.g. if A3 prices 40 joint welds
   inspected, A4's scope must also state 40, not a different number). Mismatch → `BLOCKING`,
   owning stage is whichever of A3/A4 doesn't match the source TOR quantity.

2. **Revision consistency** — A3, A4, and A5 must all reference the same TOR revision as the
   canonical opportunity record from A0. Any stage referencing a stale revision → `BLOCKING`,
   owning stage = that stage.

3. **Deadline consistency** — A5's stated validity/submission deadline must match A1's intake
   deadline (from A0's business-hours calculation). Mismatch → `BLOCKING`, owning stage `A5`.

4. **Exclusion consistency** — A5's stated exclusions must be a superset of, and consistent with,
   any exclusions A4 flagged in the compliance matrix (an `EXCEPTION` row in A4 must appear as an
   exclusion in A5, not silently dropped). Missing → `BLOCKING`, owning stage `A5`.

5. **Certificate claims match evidence** — any certification or qualification claimed in A5's
   commercial package must trace to a `CONFIRMED` entry in A0's evidence ledger. A claim backed
   only by `TBC`/`ASSUMPTION`/`PROXY` evidence → `BLOCKING`, owning stage `A5`.

6. **Pricing assumptions documented** — every A3 line item flagged as containing an assumption
   (rather than a sourced rate) must carry an explicit assumption note. An undocumented assumption
   → `BLOCKING`, owning stage `A3`.

7. **No false PASS** — for every hard gate that was `PASS` in A0's handoff snapshot, re-check
   whether the underlying evidence's `as_of` timestamp is still within its validity window at the
   time A6 runs. A gate that was `PASS` on stale evidence (e.g. a certificate that has since
   expired) → `BLOCKING`, owning stage `A2` (the strategy stage must re-confirm the decision on
   current evidence, not the snapshot at handoff time).

Severity is always `BLOCKING` for the seven checks above — there is no `ADVISORY` tier in this
skill's checklist today; if a future check is added that's genuinely advisory-only, it must be
labeled as such explicitly rather than defaulting to blocking or silently passing.
