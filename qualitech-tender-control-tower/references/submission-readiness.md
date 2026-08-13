# A7 Submission Readiness Certificate

Same discipline as A0's `system-health-certificate`: default is **NOT READY**, and every checked
box must cite the evidence behind it.

## Checklist

- [ ] `bid_decision` is `GO`, or `CONDITIONAL_GO` with every condition `RESOLVED`
- [ ] A6 Independent QA has zero open `BLOCKING` findings
- [ ] A5 commercial package's stated deadline matches A1's intake deadline
- [ ] A5's exclusions and certificate claims trace to A4 and the A0 evidence ledger respectively
      (re-confirmed by the A6 pass above, cited here for the record)
- [ ] Submission method matches what the canonical opportunity record specifies

## Hard boundary — read before wiring this to anything

`submission_readiness: READY` means the **package** is ready. It is not, and must never be treated
as, permission to actually submit. This skill has:

- no code path that uploads a file to a portal,
- no code path that sends an email,
- no code path that registers interest or contacts a buyer,

by construction (see `tests/test_regressions.py`'s network-import check, same pattern as A0's).
The literal act of submitting stays a separate, explicit, human-performed action outside this
skill, exactly as A0's `audit_privacy_external_delivery_guard` requires. A7 hands the human a
complete, verified package and a blank sign-off box — nothing more.
