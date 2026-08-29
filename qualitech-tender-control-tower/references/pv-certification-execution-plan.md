# Execution plan for a 90-day vessel-certification campaign

Companion to `pv-certification-workload-model.md`. The model says what the work costs; this says
how to sequence it so the cost is achievable. Written against PR.1121000933 (994 vessels, one-lot
delivery at D+90, no plant shutdown permitted).

## The four constraints that shape everything

1. **One-lot delivery at D+90.** No partial acceptance, so there is no revenue relief from
   finishing early on part of the population — but there is total exposure if any part slips.
2. **The PE signature is non-delegable and 79% loaded.** ~52 PE-days against 65 working days.
   Anything that pushes PE work later compresses against a wall that cannot be widened by hiring.
3. **No shutdown.** Field data is collected on a live plant, under PTW, at operations' convenience.
   Field duration is governed by access, not by inspection time.
4. **PTT has not answered the access questions.** Elevation and platform data are outstanding, so
   the scaffold quantity is unknown at bid time.

## Sequence by certification lead time, not by geography

The instinct is to work plant by plant, because that minimises travel. In the Map Ta Phut complex
that instinct is wrong: the nine plants are minutes apart, so geographic batching saves almost
nothing, while lead-time batching saves weeks.

Order the field campaign by how long the *downstream* chain is after the visit:

| Priority | Population | Why first |
|----------|-----------|-----------|
| 1 | **Group 5 — 38 vessels, nothing on paper** | Longest chain: measure → PMI → reconstruct geometry → calculate → PE rerating decision → probable client conversation about scope. If these are visited last there is no time left to resolve what they turn up. |
| 2 | **Group 4 field cases** | Bespoke triage; each one can generate a follow-up data request. |
| 3 | **Group 3 thickness cases** | Highest volume but the shortest chain — the integrity review is templated once the readings exist. |

Group 5 also carries the scope risk that has not been answered (re-rating, repair design,
replacement MDR). Finding out in week 5 that ten of them cannot be certified leaves time to raise
a variation. Finding out in week 11 does not.

## Run four streams in parallel, not one pipeline

Roughly half the population has no field dependency at all. Treating the whole scope as one
sequential pipeline idles the desk team while the field team works.

| Stream | Population | Field dependency | Window |
|--------|-----------|------------------|--------|
| **A — document-complete** | G1 443 + G2 56 = 499 | None | W2 → W9 |
| **B — design side of G3/G4** | 457 vessels' design verification | None; only the integrity conclusion waits | W3 → W10 |
| **C — field campaign** | 410 data-gap vessels | Is the dependency | W4 → W8 |
| **D — G5 reconstruction** | 38 vessels | Field, first in queue | W4 → W11 |

Stream A alone front-loads 50% of the population and makes the S-curve real rather than
aspirational. It also means a delay in PTT's access response does not stop the project — it stops
one stream.

## Blocking hold points

| Point | Gate | Owner | Consequence of slipping |
|-------|------|-------|------------------------|
| End W1 | Source freeze: 994-item register reconciled, files inventoried | PM + Document Control | Everything downstream re-baselines |
| **End W2** | **Calculation Basis approved** | **Lead PE** | **Total block — no mass production can start** |
| End W2 | Repeat-design family map complete | Lead engineer | The 366-vessel saving is forfeited |
| End W3 | Field trigger list, access plan and PTW package approved | PIS-A + PE + HSE | Field start slips week for week |
| W7 onward | Weekly batch certification release | Lead PE | PE work back-loads into a wall |
| End W12 | Internal 994 reconciliation complete | PM + QA | No correction time before D+90 |

The Calculation Basis is the single most schedule-critical document in the contract and it is
produced by the busiest person on it. Draft it in W1 in parallel with source freeze; do not let it
become a W3 activity.

## Field campaign mechanics

**Duration.** 190 insulated at ~3.5 vessels/team-day, 209 uninsulated at ~7, 11 dimensional-only
at ~10, plus 15% for induction, PTW, escort waiting and weather ≈ 98 team-days ≈ **33 working days
with three teams**. That fits, with margin, if it starts by W4.

**Insulation as a rolling wave.** The insulation contractor must work *ahead* of the UT team to
open windows and *behind* it to reinstate. Running them as one combined crew wastes both. Operate
a three-day rolling wave: open windows on day N for the vessels the UT team reaches on day N+1,
reinstate on day N+2. This requires a fixed daily lookahead schedule aligned to the PTW cycle, and
it is exactly why insulated productivity is half the uninsulated rate rather than equal to it.

**Access.** Hire two boom lifts for the two-month campaign (~THB 160,000) and use erected scaffold
only where a lift cannot reach. Erected scaffold is roughly THB 22,000 per vessel all-in against
about THB 7,500 for a lift or mobile tower, so converting even half the access cases pays for the
lifts several times over. Scaffold requests must be raised five working days ahead for permit and
erection — build that lag into the daily lookahead or the UT team stands idle.

**Data quality gate.** Every field record links to Equipment Tag, Data Gap ID, calculation revision
and PE decision, and is checked by both the collector and a reviewer before it enters a
calculation. A re-visit costs a day of a three-person crew plus, if the vessel was insulated, a
second insulation cycle. Getting it right once is the cheapest option available.

## PE loading

Do not batch PE review to the end. Target a steady ~8 PE-days per week from W7, with:

- **G1 and G3 in batches** of roughly 80 vessels per weekly review, because the family map and the
  QA pack make them substantially repetitive;
- **G5 individually**, from W6 onward as each reconstruction completes, because each one is a
  professional judgment on personal liability and cannot be reviewed in bulk.

At 79% utilisation there is no absorption capacity for a three-week absence. The named backup PE
is a continuity control, not extra manpower, and should be presented to management on that basis:
without a formally appointed second วุฒิวิศวกร, 994 statutory signatures cannot be transferred to
anyone if the lead becomes unavailable.

## Buffer

Plan internal completion at **D+78** and use W13 for correction, controlled delivery and acceptance
support. Liquidated damages run at 0.1% per day; on a price near THB 11M that is about
THB 11,000 per day, and the exposure is on the whole contract value, not on the late portion.

## What must be closed before the price is released

These are A6 gate items, not nice-to-haves:

- PTT's answers to the five scope questions of 21 August 2026 — above all whether re-rating,
  redesign, repair design and replacement MDR are in scope. Until answered, the bid carries an
  explicit exclusion and prices those as a variation.
- PTT's platform and access photographs, which convert the scaffold quantity from a band to a
  number.
- PIS-A's named roster and confirmed FTE availability, which decides how much of the desk workload
  is contract hire rather than existing payroll.
- The Lead PE's written acceptance of the fee structure, the capacity commitment and the backup
  arrangement.
- Management approval of the price against the bottom-up base cost — not against the earlier
  workbooks, whose cost side understated the field and access scope.
