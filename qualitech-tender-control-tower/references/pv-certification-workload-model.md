# Pressure-vessel certification: workload and cost model

Companion to `scripts/pv_certification_workload.py`. Written against PTT PR.1121000933 (994
vessels, Rayong Gas Separation Plant) but the structure applies to any scope where a วุฒิวิศวกร
(Senior Professional Mechanical Engineer) has to certify a population of existing vessels.

## The problem with a per-vessel lump sum

The client's price form asks for a unit price per document group and a total. It is tempting to
divide a target total by 994 and fill the boxes. That hides the only thing that drives cost: how
much of the ASME/API review chain still has to be executed for each vessel, which depends entirely
on which source documents survive.

A vessel with a complete Manufacturer's Data Report and a current thickness survey is a two-hour
desk verification. A vessel with no documents at all is a field re-rating under API 510 Section 8
— measure it, identify the material, rebuild the design calculation, and put a professional
signature on the result. Pricing both at one blended rate either loses the tender or wins it at a
loss, and which of the two happens is decided by the mix, not by the bidder.

So the model prices tasks, not vessels.

## Task library

Ten tasks, each with a code basis and an assigned role. Six run on every vessel; two are
trigger-only; two are review and signature.

| ID | Task | Code basis | Role |
|----|------|-----------|------|
| T1 | Design-input reconciliation and master-register entry | Nameplate vs data sheet vs drawing vs calculation: MAWP, MDMT, design temperature, material spec, corrosion allowance, joint efficiency | Document engineer |
| T2 | Shell and head thickness verification | ASME VIII Div 1 UG-27(c) circ./long. stress; UG-32 formed heads; allowable stress *S* from ASME II-D at design temperature | Engineer |
| T3 | Opening and nozzle reinforcement — **trigger only** | ASME VIII Div 1 UG-36…UG-42 area replacement | Engineer |
| T4 | Support, saddle, skirt, leg — **trigger only** | Zick saddle analysis (horizontal), skirt/leg check (vertical); underpins the installation certificate D-05 | Engineer |
| T5 | Fabrication and MDR review | ASME VIII UG-90…UG-99, UW-11/UW-12; **ASME IX** QW-201/QW-301/QW-484 (WPS/PQR coverage and welder qualification range); ASME II material certs; UCS-56 PWHT record; UG-99 hydrotest | Engineer |
| T6 | In-service integrity review | **API 510** §5.5/§5.6, API 574 CML selection, API 510 §7 corrosion rate and remaining life | Corrosion engineer |
| T7 | Regulatory register and form production | DLPW and DIW formats, PV001 forms, use-notification (D-01…D-07) | Technical writer |
| T8 | Independent technical review | API 510 authorised inspector peer review | Lead engineer |
| T9 | QA/QC completeness and cross-document check | Identity, revision, calculation-vs-drawing-vs-MDR-vs-form consistency | QA engineer |
| T10 | Professional review and statutory signature | Non-delegable วุฒิวิศวกร judgment | Senior PE |

### Why T3 and T4 are triggers, not blanket scope

PTT's clarification of 21 August 2026 states that the depth of the Calculation Sheet is at the
certifying engineer's discretion, and that PTT does **not** mandate coverage of every nozzle. That
is a licence to scope intelligently, and it is worth real money: running a full UG-37 area-
replacement check on every opening of 994 vessels would roughly double the engineering hours for
no additional statutory value.

The triggers, from the technical proposal §4.3:

- original calculation or design basis cannot be found or verified
- drawing conflicts with nameplate, field geometry, or alteration history
- large nozzle, unclear reinforcement detail, or an external load to consider
- repair, alteration, or material substitution history; insufficient weld/NDT evidence
- support, skirt, saddle, leg or foundation interface data incomplete
- relief-device set pressure inconsistent with MAWP
- thickness or inspection results conflict with nominal thickness or corrosion allowance

Trigger rates rise with missing documentation — 15% for a document-complete vessel, 60% for one
with nothing on paper — because absence of the original design is itself a trigger.

### Where ASME VIII Div 2 does and does not apply

Div 2 Part 5 design-by-analysis is **not** the default path here and pricing it as one would be
over-engineering the scope. The population is dominated by filters, small drums, receivers,
exchanger shells and skid-mounted vessels; Div 1 rules cover their geometry. Div 2 enters only
where a vessel was originally built to Div 2 (its MDR will say so, and the allowable-stress and
fatigue rules must then be followed consistently), or where Div 1's rules genuinely cannot
evaluate a geometry or a local load. Treat it as a per-vessel exception with a written trigger,
not as a scope-wide standard.

## Per-vessel norms by document group

Production norms — they assume a validated calculation template and a trained team. The one-off
cost of building the templates is carried separately in `PROJECT_FIXED_TASKS`.

| Group | n | Evidence profile | Path | Desk h/vessel | PE h/vessel |
|-------|---|------------------|------|---------------|-------------|
| G1 | 443 | All four categories available | Verify the existing design | ~2.9 | 0.20 |
| G2 | 56 | Partial calc/drawing; MDR + inspection available | Reconstruct the calculation from MDR-derived inputs | ~4.5 | 0.50 |
| G3 | 303 | Calc + drawing available; MDR and/or inspection varies | Verify design, close fabrication/in-service gap | ~4.1 | 0.25 |
| G4 | 154 | Multiple partial combinations | Per-vessel triage, field trigger where documents can't close it | ~5.5 | 0.50 |
| G5 | 38 | Nothing available | Field measurement → API 510 §8 rerating | ~7.5 | 1.50 |

Reasoning, group by group:

- **G1** — everything is on paper and consistent, so T2 re-runs an existing calculation against its
  own stated inputs. T5 is an indexed MDR read. The PE signature is short because the reviewer has
  already closed the file.
- **G2** — MDR and inspection exist but the design calculation does not, so T2 becomes a
  reconstruction from MDR-derived geometry and material: 2.5× the verification norm. No field trip
  is needed for most of them, because the MDR carries the geometry.
- **G3** — the design side behaves like G1; the work moves into T5/T6 because the fabrication
  and/or in-service evidence is what is missing. T5 doubles, because a partial MDR costs more to
  review than a complete one. **This group carries the bulk of the field thickness scope.**
- **G4** — bespoke per vessel. Both the reconstruction norm and the higher trigger rates apply,
  plus more reviewer and QA time to keep the triage auditable.
- **G5** — nothing on paper. T2 is a full reconstruction from measured geometry. T5 cannot be a
  fabrication review at all, so those hours go into a documented gap dossier and exception
  register instead. PE time is over seven times G1 because the engineer is rerating the vessel on
  personal liability.

### The Group 1 escape rate

A share of Group 1 will not survive verification. The usual failure is a calculation claiming a
joint efficiency the MDR's NDT extent does not support under UW-12, or a nameplate that conflicts
with the data sheet. Those vessels drop into a G2-style reconstruction mid-project. The model
carries 8%. Budgeting zero for this is the most common way a document-verification scope overruns,
because it surfaces in week 6 when the schedule has no slack left.

### The repeat-design lever

366 of the 994 vessels are repeats of an existing design. A repeat is not a second calculation:
the family leader gets a full calculation and every follower gets a delta check confirming that
geometry, material, design conditions and corrosion allowance match the leader. Only the design
tasks benefit — each follower still has its own MDR, its own thickness history and its own
statutory forms — so T5, T6, T7 and T9 are unaffected.

This is the largest engineering-led saving available on the scope, and **it only works if the
family map is built during the source-freeze week, before mass production starts.** Build it in
week 6 and the saving is already spent.

## Field model

Driven by counted data, not incidence assumptions. Source: the unique-equipment data-gap register
Qualitech sent to PTT on 24 August 2026 — 410 rows, one per Plant + Equipment No.

| Fact | Count | Consequence |
|------|-------|-------------|
| Total data-gap vessels | 410 | Field population |
| Missing inspection result only | 359 | Needs thickness/UT readings |
| Missing both drawing and inspection | 40 | Needs UT **and** dimensional capture |
| Missing drawing only | 11 | Photographs and dimensions; **no UT** |
| Insulated | 190 | Insulation removal and reinstatement required |
| Not insulated | 209 | Direct UT access |
| Insulation not stated | 11 | All of them are drawing-only cases, so no insulation cost |

**The insulation population is 190, counted.** Earlier models applied a 35% incidence to 399,
giving ~140 — an understatement of about a third, because the real incidence is 46.3%.

The 11 "not stated" rows matter: they are exactly the 11 drawing-only cases, which need
photographs and dimensions rather than thickness readings. They must not attract insulation or
scaffold cost, and the model excludes them from `ut_required`.

### Access is the open risk

The register records insulation status but **not elevation**. PTT was asked for platform and
access photographs in the same email and has not answered. So scaffold incidence is `TBC` and the
model reports a band (20% / 30% / 40% of the 399 UT vessels) rather than a point estimate.

The cost lever inside that band is the access method. Erected tube scaffold runs about
THB 22,000 per vessel once erection, hire and dismantling are counted; a mobile aluminium tower or
a boom lift is closer to THB 7,500. Hiring two boom lifts for the two-month field campaign costs
about THB 160,000 and converts a large share of the erected-scaffold cases into lift cases. That
single decision moves more money than any negotiation on inspector day rates.

### Crew rates

A flat THB 900/person-day is a helper rate. It does not buy a qualified UT Level II inspector
anywhere in Rayong. A realistic three-person crew is one qualified thickness inspector
(~THB 2,200/day), one assistant (THB 900/day) and one data/photo recorder (~THB 1,300/day) —
THB 4,400 per team-day.

## Rate discipline: sell rates are not costs

`scripts/rate_card.py` holds Qualitech's **sell** rates — what a client is charged for a day of a
role. They already contain overhead and margin. Using them as cost inputs prices the margin twice
and inflates the cost build by roughly 2.5×.

The module therefore carries three bases and defaults to `blended_cost`:

| Basis | Meaning | Desk labour on this scope |
|-------|---------|---------------------------|
| `internal_cost` | Loaded payroll cost of existing staff | ~THB 1.61M |
| `contract_hire` | Market rate for engineers brought in for the campaign | ~THB 2.55M |
| `blended_cost` | The mix actually planned (60/40) — **the correct cost input** | ~THB 1.99M |
| `sell` | The client-facing rate card — **never a cost** | ~THB 4.88M |

The blend is not arbitrary. The desk workload is about 520 man-days over 65 working days, which is
8 FTE engineers dedicated for the whole contract. PIS-A cannot free 8; `capacity_check()` compares
the requirement against the roster PIS-A confirms and reports the shortfall as contract hire. If
PIS-A confirms a bigger roster, lower `CONTRACT_HIRE_SHARE` and the cost falls — but then PIS-A
owns the consequence for its other contracts.

At the other extreme, the THB 1,300/man-day weighted average carried in earlier internal
workbooks is a labourer rate, roughly half the loaded cost of a junior engineer. It makes the
engineering scope look free.

## PE capacity is the binding constraint

The bottom-up requirement is about 413 PE-hours ≈ 52 PE-days, against 65 working days: **79%
utilisation on a single non-delegable statutory signature.**

That number is the argument for the named backup PE, and it is not a capacity argument — it is a
continuity argument. If the lead PE is unavailable for three weeks, 994 statutory signatures
cannot be transferred to anyone who is not already formally appointed. The contract fails, the
liquidated damages run, and the reference is lost. The backup allowance is cheap insurance
against that, and it should be presented to management on those terms rather than as extra
manpower.

The agreed fee structure (engagement base + THB 1,000 per vessel + resident days) works out to
about THB 25,000 per PE-day at the bottom-up hour count, which is a market senior-PE rate. The
per-vessel certification fee is therefore internally consistent — it is not, as it can look, an
arbitrary round number.

## Material identification

Without a material specification there is no allowable stress to take from ASME II-D, so a
Group 5 vessel cannot be calculated at all until the material is bounded. XRF positive material
identification closes this at roughly THB 1,200 per vessel plus instrument hire.

**Limitation to state in the proposal:** XRF establishes chemistry, not an ASME material
specification. Where the original specification cannot be recovered, the certifying engineer must
assign a conservative allowable stress — which can put the calculated MAWP below the nameplate
value and turn the vessel into a rerating case under API 510 §8. That is a scope consequence, not
a technicality, and it connects directly to the open client question below.

## The open scope question that outranks the price

The email to PTT of 21 August 2026 asked five questions and none has been answered. Question 5 is
the one that can move the cost by millions:

> In the case where a vessel does not pass, does the scope include Re-rating, Redesign, Repair
> Design, or producing a replacement MDR — or does the contractor summarise findings with
> recommendations for PTT to action?

If re-rating and repair design are in scope, Group 5 and a large part of Group 4 are a different
contract from the one modelled here. **The bid must carry an explicit exclusion covering
re-rating, redesign, repair design and replacement MDR production, priced as a variation, until
PTT answers.** Without that exclusion the bidder is silently accepting unbounded design liability
on 38 vessels it has never seen.

Questions 1–3 (three-status classification; whether a Gap/Exception Register counts as complete
delivery; whether acceptance means inspecting all 994 or certifying all 994) determine whether the
contract can be completed at all on vessels whose evidence cannot be recovered. They belong in the
A6 gate as `BLOCKED` until answered.

## What this model does not do

It produces a cost basis. It does not set a price, and nothing here is submission authority. A5
assembles the commercial package, A6 runs the QA gate, and a human approves the number that goes
in the envelope.
