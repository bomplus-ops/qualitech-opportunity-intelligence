# Service Taxonomy (Governed)

**Status: PLACEHOLDER — pending Qualitech-approved definitions.** The five categories below are
fixed by the brief; the synonym/exclusion/evidence lists under each are seed content only and
must be replaced with Qualitech's actual approved definitions before this skill is used to make
real decisions. Until replaced, `qualitech_taxonomy_matcher` must treat any fit judgment based on
these seed lists as `PROXY` evidence, never `CONFIRMED`.

The five approved categories — do not add, remove, or rename without a governance update:

1. **NDT** — Non-Destructive Testing
2. **PIS-A** — Plant Inspection Services, Track A (placeholder scope — confirm exact Qualitech definition)
3. **PIS-B** — Plant Inspection Services, Track B (placeholder scope — confirm exact Qualitech definition)
4. **MES** — Mechanical/Engineering Services (placeholder scope — confirm exact Qualitech definition)
5. **LAB** — Laboratory Testing Services

## Per-category fields (fill from governed source before production use)

For each category, the matcher requires:
- **Positive scope rules** — actual work methods/deliverables that qualify (method-based, not
  keyword-based — e.g. "radiographic testing performed by Qualitech-certified RT Level II" not
  just the word "radiography" appearing in a document).
- **Negative/exclusion rules** — adjacent work that looks similar but is out of scope.
- **Ambiguity rules** — patterns that require a human confirmation before classification (see the
  `deformation survey` example in `decision-contract.md`).
- **Required certifications** — company-level and personnel-level, kept distinct.
- **Required equipment/calibration evidence.**
- **Partner/OEM authorization requirements**, if the category can be fulfilled via a partner.

## Explicit exclusion: Fitness-for-Service (FFS)

FFS (including remaining-life certification and engineering acceptance sign-off) is **not** an
approved Qualitech capability inside this system, regardless of what the five categories above
eventually contain. Any opportunity whose scope is FFS-only:
- is classified `OUT_OF_TAXONOMY`, or
- if scope is ambiguous (FFS bundled with in-taxonomy work), gated `HOLD` for scope clarification

An opportunity must never be advanced past `HOLD`/`OUT_OF_TAXONOMY` on FFS scope by an inference
from codes/standards alone (see below).

## Codes and standards are supporting evidence only

References to ASME, API, ASTM, ISO, AWS, NACE/AMPP, TIS, or Department of Industrial Works
requirements in a tender document are **supporting evidence** that a scope item exists — they are
never, by themselves, proof that Qualitech is qualified to perform it. Qualification proof must
come from `evidence-and-gates.md`'s capability/qualification evidence chain.
