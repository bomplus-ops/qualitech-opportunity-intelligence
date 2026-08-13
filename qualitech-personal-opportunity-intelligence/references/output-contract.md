# Output Contract (Governed)

Only seven output types exist. `alert_brief_router` and `render_outputs.py` must not invent an
eighth without a spec update here first.

| Output | Trigger | Composer |
|---|---|---|
| `Critical Now` | Genuinely time-critical item needing near-term human action | `critical_now_composer` |
| `Morning Brief` | Daily | `morning_brief_composer` |
| `Weekly Watchlist` | Weekly | `weekly_watchlist_market_signal_synthesizer` |
| `Opportunity 360` | On demand | `opportunity_360_composer` |
| `A1 Candidate Pack` | `PASS + HOT_PURSUE` only | `a1_candidate_evidence_packager` |
| `Source Health Note` | Whenever coverage is `PARTIAL` or a critical source fails | `source_health_coverage_reporter` |
| `Learning Confirmation` | After user feedback changes a rule | `feedback_to_rule_learning_curator` |

## Every output must answer these six questions — `validate_output.py` rejects any output missing one

1. What is it?
2. Why does it fit or not fit Qualitech?
3. What evidence supports that conclusion?
4. What is missing?
5. What is the effective recommendation?
6. What, if anything, must Anupong do next and by when?

## Rendering rules

- `Morning Brief`: ordered by `effective_recommendation` severity then urgency. Shows what
  changed since the prior run. If nothing needs action, it leads with the literal string
  `No action required` — not a rephrased equivalent.
- `Critical Now`: only for items that truly cannot wait for the next Morning Brief. Includes the
  exact reason, deadline, evidence gap, and a one-tap decision path. Over-triggering this output
  defeats its purpose — `alert_brief_router` must suppress anything that can instead wait for the
  Morning Brief.
- `Opportunity 360`: sections for confirmed facts, system inference, proxy facts, missing sources,
  open evidence, gates, score trace, effective recommendation, next action, and audit links —
  each clearly separated, never merged into one undifferentiated summary.
- `Source Health Note`: must accompany any brief where coverage is `PARTIAL`, stating exactly
  which sources failed/weren't due and what that means for completeness.
