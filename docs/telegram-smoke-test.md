# Telegram Smoke Test

Use this after creating a bot with BotFather.

## Setup

1. Create a Telegram bot and copy the bot token.
2. Send any message to the bot from your phone.
3. Discover your chat id by opening:

```text
https://api.telegram.org/bot<TELEGRAM_BOT_TOKEN>/getUpdates
```

4. Set local environment variables:

```powershell
$env:TELEGRAM_BOT_TOKEN="<token>"
$env:TELEGRAM_ALLOWED_CHAT_ID="<chat_id>"
$env:STATE_DIR="state"
$env:POLL_TIMEOUT_SECONDS="30"
$env:LOOP_INTERVAL_SECONDS="30"
$env:SOOP_STATUS_MIN_INTERVAL_SECONDS="60"
```

## One-Tick Test

Run:

```powershell
python -m soop_summary poll-once
```

Send the bot:

```text
/watch example_streamer
```

Run `poll-once` again. The bot should reply that it is watching `example_streamer`.

## Continuous Test

Run:

```powershell
python -m soop_summary run-loop
```

In Telegram, try:

```text
/status
/submit https://vod.sooplive.co.kr/player/123
/attach_media 1 C:/path/to/local-recording.mp4
/jobs
```

The bot should reply to each command. Stop the local process with `Ctrl+C`.

## Processing Test

After `/attach_media`, configure local processing:

```powershell
$env:FFMPEG_PATH="ffmpeg"
$env:WHISPER_MODEL="small"
$env:OLLAMA_MODEL="qwen2.5:7b"
$env:OLLAMA_ENDPOINT="http://localhost:11434/api/generate"
python -m soop_summary process-once
```

The command should create a Markdown review artifact under `state/reviews` when `ffmpeg`, `faster-whisper`, and Ollama are available.

## Notes

- Keep `.env` out of Git.
- The SOOP status checker is conservative and may need marker updates if SOOP changes its page markup.
- The service does not automatically download VODs.
