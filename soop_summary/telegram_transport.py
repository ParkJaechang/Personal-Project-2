from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Callable, Protocol
from urllib import request


@dataclass(frozen=True)
class TelegramMessage:
    chat_id: int
    text: str


@dataclass(frozen=True)
class TelegramUpdate:
    update_id: int
    message: TelegramMessage | None


class TelegramGateway(Protocol):
    def get_updates(
        self,
        offset: int | None = None,
        timeout_seconds: int = 30,
    ) -> list[TelegramUpdate]:
        raise NotImplementedError


class TelegramTextHandler(Protocol):
    def handle_text(self, chat_id: int, text: str) -> None:
        raise NotImplementedError


RequestJson = Callable[[str, str, dict[str, Any]], dict[str, Any]]


class TelegramApiClient:
    def __init__(
        self,
        token: str,
        base_url: str = "https://api.telegram.org",
        request_json: RequestJson | None = None,
    ) -> None:
        self._token = token
        self._base_url = base_url.rstrip("/")
        self._request_json = request_json or _request_json

    def get_updates(
        self,
        offset: int | None = None,
        timeout_seconds: int = 30,
    ) -> list[TelegramUpdate]:
        payload: dict[str, Any] = {"timeout": timeout_seconds}
        if offset is not None:
            payload["offset"] = offset

        response = self._request_json(
            "POST",
            self._url("getUpdates"),
            payload,
        )
        return [_map_update(item) for item in response.get("result", [])]

    def send_message(self, chat_id: int, text: str) -> None:
        self._request_json(
            "POST",
            self._url("sendMessage"),
            {"chat_id": chat_id, "text": text},
        )

    def _url(self, method: str) -> str:
        return f"{self._base_url}/bot{self._token}/{method}"


class TelegramLongPoller:
    def __init__(
        self,
        gateway: TelegramGateway,
        handler: TelegramTextHandler,
        timeout_seconds: int = 30,
    ) -> None:
        self._gateway = gateway
        self._handler = handler
        self._timeout_seconds = timeout_seconds
        self.next_offset: int | None = None

    def poll_once(self) -> None:
        updates = self._gateway.get_updates(
            offset=self.next_offset,
            timeout_seconds=self._timeout_seconds,
        )
        for update in updates:
            self.next_offset = update.update_id + 1
            if update.message is None:
                continue
            self._handler.handle_text(
                chat_id=update.message.chat_id,
                text=update.message.text,
            )


def _map_update(item: dict[str, Any]) -> TelegramUpdate:
    message = item.get("message") or {}
    text = message.get("text")
    chat = message.get("chat") or {}
    mapped_message = None
    if text is not None and "id" in chat:
        mapped_message = TelegramMessage(chat_id=int(chat["id"]), text=str(text))

    return TelegramUpdate(
        update_id=int(item["update_id"]),
        message=mapped_message,
    )


def _request_json(method: str, url: str, payload: dict[str, Any]) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    http_request = request.Request(
        url,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    with request.urlopen(http_request, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))
