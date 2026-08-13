# Source Registry (Governed Schema)

`source_registry_scheduler` maintains one row per approved source. No source is polled unless it
has a row here with `access_mode` populated — an unlisted source is out of scope, not silently
included.

## Schema

| Field | Description |
|---|---|
| `source_id` | Stable identifier |
| `source_name` | Human-readable name |
| `source_type` | `PUBLIC_PROCUREMENT`, `AUTHENTICATED_PORTAL`, `MAILBOX`, `DOCUMENT_UPLOAD` |
| `cadence` | Poll frequency (e.g. `hourly`, `daily`) |
| `access_mode` | `PUBLIC` or `AUTHENTICATED` — if `AUTHENTICATED`, connector must exist and be configured before this source is ever polled |
| `owner` | Who is accountable for this source's connector/credentials |
| `last_successful_run` | Timestamp |
| `next_due_run` | Timestamp |
| `current_health` | `PARSED`, `PARTIAL`, `FAILED`, `NOT_DUE`, `NOT_CONNECTED` |

## Seed rows (placeholder — populate with Qualitech's actual approved sources)

No sources are configured yet. Until real rows are added here, `public_procurement_collector` and
`authenticated_invitation_intake` have nothing to poll, and every coverage report must read
`NOT_CONNECTED` for all five taxonomy categories rather than implying coverage that doesn't exist.

## Coverage truthfulness rule

`source_health_coverage_reporter` must label overall coverage `PARTIAL` if **any** due source is
not `PARSED`. Coverage is `FULL` only when every due source for the reporting window is `PARSED`.
A `PARTIAL` or `NOT_CONNECTED` state must never be summarized as "no opportunities found" — those
are two different claims and collapsing them is exactly the failure mode this registry exists to
prevent.
