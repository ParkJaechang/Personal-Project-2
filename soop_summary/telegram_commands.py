from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Command:
    name: str
    args: list[str]
    raw: str


def parse_command(text: str) -> Command:
    raw = text.strip()
    if raw.startswith(("http://", "https://")):
        return Command("submit", [raw], raw)

    if not raw.startswith("/"):
        return Command("unknown", [], raw)

    parts = raw.split()
    name = parts[0].lstrip("/").split("@", 1)[0].lower()
    return Command(name, parts[1:], raw)
