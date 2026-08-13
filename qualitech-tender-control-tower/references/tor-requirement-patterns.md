# TOR Requirement Extraction Patterns (Governed — Real Sourced)

Backs `scripts/tor_requirement_extractor.py`. Every pattern here was built and verified against
an actual PTT TOR: **"จัดจ้างปรับปรุงระบบ Water spray สำหรับ Sphere tank พื้นที่ Tank Farm"**
(SAP PR No. 1121000906, Rev.3, PTT Public Company Limited, Rayong Gas Separation Plant), not
invented from a generic template.

## Known real-world extraction hazard: PDF text-layer corruption

Thai-language PDF text extraction (at least via the pipeline used to source this document)
displaces tone marks and vowel signs by roughly one character position — e.g. "ต้อง" (must)
extracts as "ตองท ้" with the mai-tho mark shifted onto the next word. This is **not** a rare edge
case; it appeared in every paragraph of the source document. A naive substring/regex match on
clean Thai phrases will silently fail to match a large fraction of real TOR text.

**The fix used here**: strip whitespace and the specific Thai combining characters that get
displaced (tone marks U+0E48–U+0E4B, vowel signs U+0E31/U+0E34–E3A/U+0E47–E4E) from *both* the
search text and the pattern before matching, leaving a consonant-and-digit "skeleton" that's
stable regardless of where the diacritics landed. This was tested against six real excerpts from
the source TOR and matched all six correctly — see `tests/test_regressions.py`'s extractor tests.
This is a workaround for one specific extraction pipeline's corruption pattern, not a general Thai
NLP solution — if a future source produces clean text, the stripping step is harmless (matches
just as well) but stops being necessary.

## Extracted patterns (numeric, high-confidence)

1. **Minimum registered capital** — "ทุนจดทะเบียน...ไม่ต่ำกว่า [N] ล้านบาท" → THB, ×1,000,000.
   Real example: 10 ล้านบาท (10,000,000 THB) — TOR §2.8.
2. **Minimum project experience value** — "ผลงานอย่างน้อย 1 สัญญาที่มีมูลค่าไม่น้อยกว่า [N] บาท"
   within a stated calendar-year window. Real example: 10,000,000 THB within 10 calendar years
   (2559–2568 BE) for main scope — TOR §2.10; a *separate*, lower threshold (500,000 THB) applies
   specifically to Rope Access subcontractor experience — TOR §2.11. **A TOR can state more than
   one experience threshold for different scope items — extract all matches, don't stop at the
   first.**
3. **Bid validity period** — "ยืนราคาไม่น้อยกว่า [N] วัน". Real example: 90 days — TOR §5.1.
4. **Performance bond percentage** — "หลักประกันการปฏิบัติตามสัญญา...อัตราร้อยละ [N] ของสัญญา".
   Real example: 10% — TOR §13.1.
5. **Liquidated-damages rate** — "ค่าปรับ...อัตราร้อยละ [N] ต่อวัน". Real example: 0.1%/day of the
   undelivered contract value — TOR §11.
6. **Defects-warranty period** — "รับประกันความชำรุดบกพร่อง...ไม่น้อยกว่า [N] วัน" nับ from
   acceptance. Real example: 365 days, with a 30-day repair window on notice — TOR §12.

## Qualitative patterns (documented, not regex-extracted — too free-text to pattern-match reliably)

- **Personnel professional-engineer sign-off** — specific deliverables (hydraulic calculations,
  coverage-area calculations, pipe-support verification) require sign-off by a licensed
  "สามัญวิศวกร สาขาวิศวกรรมเครื่องกล" (Senior/Sanyan mechanical engineer). This is a
  personnel-specific evidence requirement (see A0's `evidence-and-gates.md` company-vs-personnel
  distinction) — company-level engineering capability does not satisfy it.
- **Rope Access certification** — IRATA or SPRAT certification, not expired, plus a Level 3
  supervisor on-site at all times during rope-access work (TOR §2.3.4).
- **Third-party weld qualification** — welder testing must be certified by an independent
  third-party body (e.g. per AWS), not self-certified (TOR §1.3.1, §1.3.12).
- **Specialty facility certification** — testing/inspection of LPG facilities requires
  certification recognized by Thailand's Department of Industrial Works / Department of Energy
  Business (TOR §2.12) — a company-level license, distinct from personnel certs above.
- **Audited financial statements** — 3 most recent fiscal years, audited by a CPA (TOR §2.14).
- **NDT acceptance coverage** — varies by weld category: Visual 100%, PT root-pass 100%, RT 20%
  (shop), RT/UT Phased Array 20% (field, hydrostatic-testable piping), 100% (tie-in joints and
  fillet welds) — TOR §1.3.11. Extracting these into A4's compliance matrix should preserve the
  percentage and the specific weld category it applies to, not collapse to a single "NDT: yes/no."
- **Award criterion** — lowest total price only (TOR §7.1–7.2) in this TOR; not all Qualitech TORs
  are price-only, so this must be confirmed per opportunity, not assumed as a default.

## Using this in A1/A4

`tor_requirement_extractor.extract_all(tor_text)` returns the six numeric patterns as structured
findings. Feed these into A1 intake's evidence gathering and A4's compliance-matrix requirement
rows. A pattern that doesn't match returns nothing for that check — it does **not** get silently
treated as "not required." Any requirement type not covered above still needs a human/LLM read of
the actual TOR text; this extractor narrows the numeric anchors, it doesn't replace reading the
document.
