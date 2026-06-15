# Personal Project 2

Telegram-first MVP for helping SOOP viewers produce timeline summaries for streamers that do not have structured VOD timelines.

## Current Product Shape

This project is not an automatic SOOP VOD downloader. The MVP is intentionally semi-automatic:

1. The operator sends `/watch <broadcaster_id>` to a private Telegram bot.
2. The service watches only that broadcaster until it observes a live broadcast and then an offline transition.
3. The bot notifies the operator that the broadcast appears to have ended.
4. The operator manually sends the VOD link.
5. The service queues transcription and summarization work.
6. A human reviews the output before anything is shared publicly.

## Why This Shape

SOOP Open API access is not viable for this project based on prior attempts, and automated VOD collection creates legal and operational risk. The first version keeps automation around notifications and job orchestration, while VOD submission remains manual.

## Repository Status

This repository is being prepared locally in:

```text
C:\Users\PJC\Documents\SOOP\Personal-Project-2
```

GitHub remote:

```text
ParkJaechang/Personal-Project-2
```

The local `main` branch is pushed to `origin/main`.

## Quick Start

Run the test suite:

```powershell
python -m unittest discover -s tests -v
```

Run a tiny local command parsing smoke test:

```powershell
python -m soop_summary parse "/watch example_streamer"
```

Run one local bot tick after setting environment variables:

```powershell
$env:TELEGRAM_BOT_TOKEN="replace-me"
$env:TELEGRAM_ALLOWED_CHAT_ID="123456789"
python -m soop_summary poll-once
```

Run continuously on a PC:

```powershell
$env:TELEGRAM_BOT_TOKEN="replace-me"
$env:TELEGRAM_ALLOWED_CHAT_ID="123456789"
$env:LOOP_INTERVAL_SECONDS="30"
python -m soop_summary run-loop
```

Process one `media_ready` job after `ffmpeg`, `faster-whisper`, and Ollama are configured:

```powershell
$env:TELEGRAM_BOT_TOKEN="replace-me"
$env:FFMPEG_PATH="ffmpeg"
$env:WHISPER_MODEL="small"
$env:OLLAMA_MODEL="qwen2.5:7b"
python -m soop_summary process-once
```

## Important Docs

- `docs/project-brief.md`: product context, constraints, and handoff notes
- `docs/backlog.md`: near-term work queue
- `docs/telegram-smoke-test.md`: manual Telegram bot smoke test
- `docs/superpowers/specs/2026-06-16-telegram-watch-mvp-design.md`: approved MVP design
- `docs/superpowers/plans/2026-06-16-telegram-watch-mvp.md`: implementation plan

## Local Development Notes

The current implementation is deliberately small and dependency-light. The core logic uses the Python standard library so another machine can run tests immediately after cloning.

Implemented runtime pieces:

- Telegram Bot API long polling through `TelegramApiClient` and `TelegramLongPoller`
- `/watch`, `/status`, `/submit`, `/attach_media`, `/jobs` command handling
- Conservative SOOP channel status checking through `SoopStatusProvider`
- Minimum SOOP status polling interval through `SOOP_STATUS_MIN_INTERVAL_SECONDS`
- JSON-backed watch and job repositories under `STATE_DIR`
- Continuous local runner through `python -m soop_summary run-loop`
- Manual media attachment and `media_ready` job workflow
- ffmpeg audio extraction command wrapper for local media files
- Processing pipeline interfaces for transcription, summarization, and Markdown review output
- Optional `FasterWhisperTranscriber` and `OllamaSummarizer` adapters
- `python -m soop_summary process-once` for one `media_ready` job

Planned external dependencies for later phases:

- Worker queue: Redis + RQ or Celery
- Review UI: FastAPI/Next.js or another local interface
