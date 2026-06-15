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

## Verified

Run from `C:\Users\PJC\Documents\SOOP\Personal-Project-2`:

```powershell
python -m unittest discover -s tests -v
```

Expected result: seven passing tests.

## Continue From Another PC

1. Clone or open `https://github.com/ParkJaechang/Personal-Project-2`.
2. Pull the latest `main` branch:

```powershell
git pull --ff-only
```

3. Read `README.md`.
4. Read `docs/project-brief.md`.
5. Read `docs/backlog.md`.
6. Continue with Telegram transport and a conservative SOOP status checker adapter.

## Important Constraint

Do not turn this into an automatic VOD downloader as the first product shape. Keep VOD submission manual until rights, streamer consent, and platform behavior are clearer.
