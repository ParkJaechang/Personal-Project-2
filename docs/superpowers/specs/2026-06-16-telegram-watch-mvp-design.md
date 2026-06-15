# Telegram Watch MVP Design

## Summary

Personal Project 2 starts as a Telegram-only, semi-automatic assistant for SOOP broadcast timeline work. The system watches a broadcaster only when the operator explicitly requests it, alerts after a live-to-offline transition, accepts a manually supplied VOD link, and queues downstream transcription/summarization work.

## Goals

- Let the operator start a one-shot watch with `/watch <broadcaster_id>`.
- Avoid alerting unless the service has first observed the broadcaster live.
- Accept VOD links either as `/submit <url>` or a bare SOOP URL.
- Create a queued job record for later media processing.
- Keep the first implementation dependency-light and testable.

## Non-Goals

- No automatic VOD downloading in the first implementation.
- No SOOP Open API integration.
- No public web UI yet.
- No STT or LLM worker in the first code slice.

## Architecture

The first implementation separates domain logic from network integration. Telegram, SOOP status checking, storage, STT, and LLM workers will be adapters around a tested core.

Core units:

- `telegram_commands`: parses incoming Telegram text into normalized commands.
- `watch_service`: manages one-shot watch sessions and live/offline transitions.
- `submissions`: validates submitted VOD links and creates queued jobs.

Future adapters:

- Telegram long polling or webhook adapter
- SOOP status checker adapter
- SQLite/PostgreSQL repository adapter
- Worker queue adapter
- STT and summarization workers

## Data Flow

1. Telegram text arrives.
2. Parser converts it to a command.
3. `/watch` creates or replaces a watch session for `(chat_id, broadcaster_id)`.
4. Poller asks the status provider for each active session.
5. `waiting_for_live -> live` happens when live is observed.
6. `live -> ended_notified` happens when offline is observed after live.
7. Notification adapter sends an end alert.
8. Submitted VOD URL creates a queued job.

## Error Handling

- Unknown commands are parsed as `unknown` without raising.
- Missing command arguments are represented by empty argument lists so the transport layer can send a friendly message.
- Non-SOOP VOD links are rejected by `SubmitService`.
- Watch sessions do not alert on an initial offline status.

## Testing

Use Python `unittest` for the first slice to avoid setup friction on a new PC. Tests cover:

- Telegram command parsing
- Bare SOOP URL parsing as a submit command
- Watch creation
- Live-to-offline notification behavior
- No false alert while initially offline
- VOD submission job creation
- Non-SOOP URL rejection

## Open Risks

- SOOP status detection without API may require HTML observation and can break.
- VOD link accessibility can vary by permissions, age gates, subscriptions, or retention.
- Public sharing of generated summaries needs clear opt-out and moderation policy.
