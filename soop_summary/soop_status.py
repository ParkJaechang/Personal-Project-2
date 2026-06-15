from __future__ import annotations

from typing import Callable
from urllib import request
from urllib.parse import quote


FetchText = Callable[[str], str]


class SoopStatusProvider:
    def __init__(
        self,
        base_url: str = "https://ch.sooplive.co.kr",
        fetch_text: FetchText | None = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._fetch_text = fetch_text or _fetch_text

    def get_status(self, broadcaster_id: str) -> str:
        try:
            html = self._fetch_text(self._channel_url(broadcaster_id))
        except OSError:
            return "unknown"

        normalized = _compact(html)
        if _contains_any(normalized, _LIVE_MARKERS):
            return "live"
        if _contains_any(normalized, _OFFLINE_MARKERS):
            return "offline"
        return "offline"

    def _channel_url(self, broadcaster_id: str) -> str:
        safe_id = quote(broadcaster_id.strip(), safe="")
        return f"{self._base_url}/{safe_id}"


_LIVE_MARKERS = (
    '"islive":true',
    '"is_live":true',
    '"livestate":"live"',
    '"broadcaststatus":"live"',
    "방송중",
)

_OFFLINE_MARKERS = (
    '"islive":false',
    '"is_live":false',
    '"livestate":"offline"',
    '"broadcaststatus":"offline"',
    "방송중이아닙니다",
)


def _compact(text: str) -> str:
    return "".join(text.lower().split())


def _contains_any(text: str, markers: tuple[str, ...]) -> bool:
    return any(marker in text for marker in markers)


def _fetch_text(url: str) -> str:
    http_request = request.Request(
        url,
        headers={
            "User-Agent": "Personal-Project-2/0.1 (+manual VOD timeline assistant)",
        },
    )
    with request.urlopen(http_request, timeout=30) as response:
        return response.read().decode("utf-8", errors="replace")
