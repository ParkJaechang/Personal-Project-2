# Backlog

## Now

- Done: create the local project skeleton and handoff docs.
- Done: implement command parsing, watch session state transitions, and VOD submission job creation.
- Done: commit the initial local state.
- Done: create `ParkJaechang/Personal-Project-2` on GitHub and push this repository.
- Done: add Telegram long polling and command handling.
- Done: add conservative SOOP status checker adapter.
- Done: add JSON persistence for watch sessions and jobs.
- Done: add continuous local runner.
- Done: add real Telegram smoke test notes.
- Done: add throttling/backoff around SOOP status polling.
- Done: add worker-style job status workflow.
- Done: add local media attachment command.
- Done: add ffmpeg audio extraction wrapper.
- Done: add processing pipeline interfaces and Markdown review output.
- Done: add optional faster-whisper transcriber adapter.
- Done: add optional Ollama summarizer adapter.
- Done: add `process-once` CLI command for one `media_ready` job.

## Next

- Add a real end-to-end smoke test on this PC with BotFather token, ffmpeg, faster-whisper, and Ollama.
- Add a review UI for summary and timeline edits.
- Add streamer opt-out and public sharing policy.

## Later

- Replace in-process processing with Redis/RQ or Celery if jobs become long-running.
