# Handoff

## What This Project Is

Personal Project 2 is a Telegram-first assistant for semi-automatic SOOP broadcast timeline work.

The operator starts a one-shot watch with `/watch <broadcaster_id>`. The service should eventually detect a live-to-offline transition, notify the operator on Telegram, accept a manually supplied VOD link, and queue transcription plus local-LLM summarization work.

## Current Local State

- Local path: `C:\Users\PJC\Documents\SOOP\Personal-Project-2`
- Branch: `main`
- Local commits:
  - `a8b264e Initial Telegram watch MVP`
  - `acbc40f Document handoff and upload blocker`
  - `0ef87cf Update handoff after GitHub upload`
- Remote: `https://github.com/ParkJaechang/Personal-Project-2.git`
- Remote is configured locally as `origin`, and `main` tracks `origin/main`.

## Implemented

- Telegram command parser:
  - `/watch streamer123` becomes `Command(name="watch", args=["streamer123"])`
  - Bare SOOP URLs become `submit` commands
- Watch service:
  - Creates `waiting_for_live` sessions
  - Moves to `live` only after live status is observed
  - Sends one notification after `live -> offline`
  - Does not notify on initial offline status
- Submission service:
  - Accepts SOOP and legacy AfreecaTV hosts
  - Rejects non-SOOP links
  - Creates queued jobs
- Telegram runtime:
  - Long polling client maps Telegram Bot API updates
  - Bot service handles `/watch`, `/status`, `/submit`, `/attach_media`, `/jobs`
  - Optional `TELEGRAM_ALLOWED_CHAT_ID` restricts who can use the bot
- Persistence:
  - Watch sessions are stored in `STATE_DIR/watches.json`
  - Jobs are stored in `STATE_DIR/jobs.json`
- SOOP status:
  - Channel pages are fetched from `https://ch.sooplive.co.kr/<broadcaster_id>`
  - Explicit live/offline markers are parsed conservatively
  - Fetch failures return `unknown`
- Runner:
  - `python -m soop_summary poll-once` performs one Telegram poll and one watch-status poll
  - `python -m soop_summary run-loop` repeats the same tick every `LOOP_INTERVAL_SECONDS`
  - `SOOP_STATUS_MIN_INTERVAL_SECONDS` throttles repeated status fetches per broadcaster
- Processing:
  - `/attach_media <job_id> <local_media_path>` marks a queued job as `media_ready`
  - `FfmpegAudioExtractor` builds and runs local audio extraction commands
  - `JobProcessor` processes `media_ready` jobs through extractor/transcriber/summarizer/review-writer interfaces
  - `MarkdownReviewWriter` creates a review file with summary, timeline, and transcript
  - `FasterWhisperTranscriber` lazily loads `faster-whisper`
  - `OllamaSummarizer` calls an Ollama-compatible `/api/generate` endpoint
  - `python -m soop_summary process-once` processes one `media_ready` job

## Verified

Run from `C:\Users\PJC\Documents\SOOP\Personal-Project-2`:

```powershell
python -m unittest discover -s tests -v
```

Expected result: 47 passing tests.

## Continue From Another PC

1. Clone or open `https://github.com/ParkJaechang/Personal-Project-2`.
2. Pull the latest `main` branch:

```powershell
git pull --ff-only
```

3. Read `README.md`.
4. Read `docs/project-brief.md`.
5. Read `docs/backlog.md`.
6. Copy `.env.example` to `.env` or set equivalent environment variables.
7. Run one bot tick with `python -m soop_summary poll-once`.
8. For continuous local use, run `python -m soop_summary run-loop`.
9. Follow `docs/telegram-smoke-test.md` for a manual Telegram check.
10. After submitting a VOD link, attach a local media file with `/attach_media <job_id> <path>`.
11. Configure `ffmpeg`, `faster-whisper`, and Ollama, then run `python -m soop_summary process-once`.

## Important Constraint

Do not turn this into an automatic VOD downloader as the first product shape. Keep VOD submission manual until rights, streamer consent, and platform behavior are clearer.
