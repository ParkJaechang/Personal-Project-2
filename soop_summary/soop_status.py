from __future__ import annotations

from time import monotonic as default_monotonic
from typing import Callable, Protocol
from urllib import request
from urllib.parse import quote


FetchText = Callable[[str], str]


class StatusProviderLike(Protocol):
    def get_status(self, broadcaster_id: str) -> str:
        raise NotImplementedError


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


class ThrottledStatusProvider:
    def __init__(
        self,
        inner: StatusProviderLike,
        min_interval_seconds: int,
        monotonic: Callable[[], float] = default_monotonic,
    ) -> None:
        self._inner = inner
        self._min_interval_seconds = min_interval_seconds
        self._monotonic = monotonic
        self._cache: dict[str, tuple[float, str]] = {}

    def get_status(self, broadcaster_id: str) -> str:
        now = self._monotonic()
        cached = self._cache.get(broadcaster_id)
        if cached is not None:
            checked_at, status = cached
            if now - checked_at < self._min_interval_seconds:
                return status

        status = self._inner.get_status(broadcaster_id)
        self._cache[broadcaster_id] = (now, status)
        return status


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
