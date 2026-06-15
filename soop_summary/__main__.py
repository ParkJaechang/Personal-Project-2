from __future__ import annotations

import sys

from soop_summary.app import build_components, build_processor, process_once, run_loop, run_once
from soop_summary.config import AppConfig
from soop_summary.telegram_commands import parse_command


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        print("Usage: python -m soop_summary parse \"<telegram text>\" | poll-once | run-loop | process-once")
        return 2

    cli_command = args[0]
    if cli_command == "parse":
        if len(args) < 2:
            print("Usage: python -m soop_summary parse \"<telegram text>\"")
            return 2
        command = parse_command(" ".join(args[1:]))
        print(f"name={command.name}")
        print(f"args={command.args}")
        return 0

    if cli_command == "poll-once":
        try:
            config = AppConfig.from_env()
        except ValueError as exc:
            print(str(exc))
            return 1
        run_once(build_components(config))
        return 0

    if cli_command == "run-loop":
        try:
            config = AppConfig.from_env()
        except ValueError as exc:
            print(str(exc))
            return 1
        run_loop(
            build_components(config),
            interval_seconds=config.loop_interval_seconds,
        )
        return 0

    if cli_command == "process-once":
        try:
            config = AppConfig.from_env()
        except ValueError as exc:
            print(str(exc))
            return 1
        job = process_once(build_processor(config))
        if job is None:
            print("No media_ready jobs.")
        else:
            print(f"Processed job #{job.id}: {job.status}")
        return 0

    print(f"Unknown CLI command: {cli_command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
