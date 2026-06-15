from __future__ import annotations

import sys

from soop_summary.telegram_commands import parse_command


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        print("Usage: python -m soop_summary \"<telegram text>\"")
        return 2

    command = parse_command(" ".join(args))
    print(f"name={command.name}")
    print(f"args={command.args}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
