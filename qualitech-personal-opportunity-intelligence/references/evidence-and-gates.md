# Evidence Labels & Hard Gates (Governed)

## Evidence labels

Every material fact stored in the Evidence Provenance Ledger carries exactly one label:

| Label | Meaning | Can it satisfy a mandatory requirement? |
|---|---|---|
| `CONFIRMED` | Sourced directly from a current, authoritative document/record with retrievable provenance | Yes |
| `TBC` | Referenced but not yet retrieved/verified (e.g. "certificate on file" with no document link) | No |
| `ASSUMPTION` | Inferred by the system with no direct source | No |
| `PROXY` | Sourced from a related-but-not-exact-match document (e.g. a historical TOR standing in for a missing current one, or a seed taxonomy rule standing in for a governed one) | No |

**Hard rule:** `TBC`, `ASSUMPTION`, and `PROXY` evidence must never be silently upgraded to
`CONFIRMED`. Upgrading requires a new, directly-sourced fact replacing the old one — never a
re-label of the same fact.

**Hard rule:** A missing current governing document (e.g. current TOR) must never be silently
replaced by a historical/proxy version. The proxy may be used for planning context, but it stays
labeled `PROXY` and its use must be visible in the Opportunity 360 view's "proxy facts" section.

## Capability & qualification evidence chain

Company-level certification and personnel-level qualification are **separate evidence types** and
must never substitute for each other:

- A requirement that names a specific personnel qualification (e.g. "RT Level II inspector on
  site") is satisfied only by `CONFIRMED` evidence of that specific person/role's current,
  unexpired qualification.
- A company-level certificate (e.g. an ISO or scheme accreditation held by Qualitech as an
  organization) satisfies only company-level requirements, never a personnel-specific one, no
  matter how related the two look.
- Expired evidence never passes. Evidence with an unknown/unconfirmed expiry is `HOLD`, not a
  pass and not an automatic `BLOCKED` — `BLOCKED` requires *confirmed* non-compliance or inability,
  not merely unconfirmed status.

## The five hard gates

`hard_gate_evaluator` returns one status per gate — `PASS`, `HOLD`, or `BLOCKED` — with a reason
required for every non-`PASS` result:

1. **Qualification / Evidence Gate** — are all mandatory certifications, licences, personnel
   qualifications, equipment, and calibration records `CONFIRMED` and unexpired?
2. **Deadline Gate** — does effective preparation time (see `business_hours.py`) leave enough
   window to realistically prepare a compliant submission?
3. **Partner / OEM Gate** — if the scope requires a partner or OEM authorization, is that
   authorization `CONFIRMED` and current?
4. **Mobilization / Resources Gate** — are personnel and equipment actually available for the
   opportunity's timeline (not just qualified in principle, but free)?
5. **Geography / Logistics Gate** — is the site location within a serviceable range given current
   mobilization capacity?

## Decision precedence (must be enforced identically in code and in output)

1. Confirmed inability, explicit exclusion, or a disqualifying requirement → **`BLOCKED`**
2. Missing, expired, ambiguous, proxy-only, or unverified mandatory evidence → **`HOLD`**
3. All five gates `PASS` → the score tier becomes the effective recommendation
4. A high score never overrides a non-`PASS` gate — see `gate_override_recommendation_resolver`
   in `decision-contract.md`.
