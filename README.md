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

It is intended to be pushed to:

```text
ParkJaechang/Personal-Project-2
```

GitHub repository creation is blocked until a repository-creation-capable credential or tool is available. The current GitHub connector can access existing repositories but does not expose repository creation.

## Quick Start

Run the test suite:

```powershell
python -m unittest discover -s tests -v
```

Run a tiny local command parsing smoke test:

```powershell
python -m soop_summary "/watch example_streamer"
```

## Important Docs

- `docs/project-brief.md`: product context, constraints, and handoff notes
- `docs/backlog.md`: near-term work queue
- `docs/superpowers/specs/2026-06-16-telegram-watch-mvp-design.md`: approved MVP design
- `docs/superpowers/plans/2026-06-16-telegram-watch-mvp.md`: implementation plan

## Local Development Notes

The current implementation is deliberately small and dependency-light. The core logic uses the Python standard library so another machine can run tests immediately after cloning.

Planned external dependencies for later phases:

- Telegram bot runtime: `python-telegram-bot` or FastAPI webhook endpoint
- Worker queue: Redis + RQ or Celery
- Media processing: `ffmpeg`
- STT: `faster-whisper`
- Local LLM: Ollama or llama.cpp-compatible server
