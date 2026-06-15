# Project Brief

## One-Sentence Goal

Build a Telegram-first assistant that tells the operator when a watched SOOP broadcast appears to have ended, accepts a manually supplied VOD link, and prepares a transcription plus summary timeline workflow.

## Target User

The first user is the project owner/operator. The tool supports a public-interest workflow: helping streamers and viewers by creating timelines for broadcasts that otherwise have no useful summary.

## Product Boundaries

- The MVP does not use SOOP Open API.
- The MVP does not bypass access controls.
- The MVP does not automatically scrape or download VOD media.
- The MVP asks the operator to manually provide a VOD link after a broadcast ends.
- Original video/audio should not be retained longer than necessary.
- Summaries should be reviewed before public sharing.
- Streamer opt-out should be respected when this becomes public.

## MVP Flow

1. Operator sends `/watch <broadcaster_id>` in Telegram.
2. The service registers a one-shot watch session.
3. The status checker polls the broadcaster at a conservative interval.
4. The service only sends an end alert after it has seen the broadcaster live at least once.
5. Operator replies with a SOOP VOD link or sends `/submit <url>`.
6. The service creates a queued processing job.
7. Later workers will extract audio, transcribe, summarize, and produce a timeline.

## Current Implementation Scope

This first code slice implements the local domain model only:

- Telegram command parsing
- One-shot watch session state transitions
- Submission validation and queued job creation
- Telegram long polling and command handling
- Conservative SOOP status checking
- JSON persistence for watch sessions and jobs
- Continuous local runner for polling Telegram and watched broadcaster status
- Manual media attachment and job status updates
- Local media processing pipeline interfaces through audio extraction, transcription, summarization, and Markdown review output
- Optional adapters for `faster-whisper` and Ollama-compatible local LLMs
- CLI processing command for one `media_ready` job

It intentionally keeps network integrations dependency-light and injectable. Tests use fake Telegram and SOOP adapters; the runtime uses the Python standard library.

## Repository Handoff

A new worker on another PC should start here:

1. Read `README.md`.
2. Read this file.
3. Read `docs/backlog.md`.
4. Run `python -m unittest discover -s tests -v`.
5. Continue from `docs/superpowers/plans/2026-06-16-telegram-watch-mvp.md`.

## Repository Status

The repository is available at `https://github.com/ParkJaechang/Personal-Project-2`. Local `main` tracks `origin/main`.
