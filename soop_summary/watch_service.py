from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


WAITING_FOR_LIVE = "waiting_for_live"
LIVE = "live"
ENDED_NOTIFIED = "ended_notified"


@dataclass(frozen=True)
class WatchSession:
    chat_id: int
    broadcaster_id: str
    state: str


@dataclass(frozen=True)
class Notification:
    chat_id: int
    text: str


class StatusProvider(Protocol):
    def get_status(self, broadcaster_id: str) -> str:
        raise NotImplementedError


class Notifier(Protocol):
    def notify(self, chat_id: int, text: str) -> None:
        raise NotImplementedError


class WatchRepository(Protocol):
    def save(self, session: WatchSession) -> WatchSession:
        raise NotImplementedError

    def list_active(self) -> list[WatchSession]:
        raise NotImplementedError

    def list_all(self) -> list[WatchSession]:
        raise NotImplementedError


class MemoryWatchRepository:
    def __init__(self) -> None:
        self._sessions: dict[tuple[int, str], WatchSession] = {}

    def save(self, session: WatchSession) -> WatchSession:
        self._sessions[(session.chat_id, session.broadcaster_id)] = session
        return session

    def list_active(self) -> list[WatchSession]:
        return [
            session
            for session in self._sessions.values()
            if session.state in {WAITING_FOR_LIVE, LIVE}
        ]

    def list_all(self) -> list[WatchSession]:
        return list(self._sessions.values())


class RecordingNotifier:
    def __init__(self) -> None:
        self.messages: list[Notification] = []

    def notify(self, chat_id: int, text: str) -> None:
        self.messages.append(Notification(chat_id=chat_id, text=text))


class WatchService:
    def __init__(
        self,
        repository: WatchRepository,
        status_provider: StatusProvider,
        notifier: Notifier,
    ) -> None:
        self._repository = repository
        self._status_provider = status_provider
        self._notifier = notifier

    def watch(self, chat_id: int, broadcaster_id: str) -> WatchSession:
        session = WatchSession(
            chat_id=chat_id,
            broadcaster_id=broadcaster_id,
            state=WAITING_FOR_LIVE,
        )
        return self._repository.save(session)

    def poll_once(self) -> None:
        for session in self._repository.list_active():
            status = self._status_provider.get_status(session.broadcaster_id)
            normalized_status = status.strip().lower()

            if session.state == WAITING_FOR_LIVE and normalized_status == LIVE:
                self._repository.save(_replace_state(session, LIVE))
                continue

            if session.state == LIVE and normalized_status == "offline":
                self._repository.save(_replace_state(session, ENDED_NOTIFIED))
                self._notifier.notify(
                    session.chat_id,
                    f"{session.broadcaster_id} broadcast appears to have ended. Send the VOD link to queue summary work.",
                )


def _replace_state(session: WatchSession, state: str) -> WatchSession:
    return WatchSession(
        chat_id=session.chat_id,
        broadcaster_id=session.broadcaster_id,
        state=state,
    )
