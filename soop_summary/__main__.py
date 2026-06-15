from __future__ import annotations

import sys

from soop_summary.app import build_components, run_once
from soop_summary.config import AppConfig
from soop_summary.telegram_commands import parse_command


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        print("Usage: python -m soop_summary parse \"<telegram text>\" | poll-once")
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
        config = AppConfig.from_env()
        run_once(build_components(config))
        return 0

    print(f"Unknown CLI command: {cli_command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
