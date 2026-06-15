# Backlog

## Now

- Done: create the local project skeleton and handoff docs.
- Done: implement command parsing, watch session state transitions, and VOD submission job creation.
- Done: commit the initial local state.
- Done: create `ParkJaechang/Personal-Project-2` on GitHub and push this repository.
- Done: add Telegram long polling and command handling.
- Done: add conservative SOOP status checker adapter.
- Done: add JSON persistence for watch sessions and jobs.

## Next

- Add a continuous Windows runner around `python -m soop_summary poll-once`.
- Add real Telegram smoke test notes after BotFather token is available.
- Add throttling/backoff around SOOP status polling.

## Later

- Add worker queue and job status updates.
- Add `ffmpeg` audio extraction.
- Add `faster-whisper` transcription.
- Add local LLM summarization through Ollama or llama.cpp.
- Add a review UI for summary and timeline edits.
- Add streamer opt-out and public sharing policy.
