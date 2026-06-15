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

It intentionally does not start network integrations yet. That keeps behavior testable before adding Telegram, SOOP page checks, STT, and local LLM dependencies.

## Repository Handoff

A new worker on another PC should start here:

1. Read `README.md`.
2. Read this file.
3. Read `docs/backlog.md`.
4. Run `python -m unittest discover -s tests -v`.
5. Continue from `docs/superpowers/plans/2026-06-16-telegram-watch-mvp.md`.

## Known Blocker

The local machine does not have GitHub CLI installed, and the connected GitHub app currently exposes repository/file/PR tools for existing repositories but not a create-repository tool. Create `ParkJaechang/Personal-Project-2` manually or provide a GitHub token/CLI auth, then push `C:\Users\PJC\Documents\SOOP\Personal-Project-2`.
