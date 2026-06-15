from __future__ import annotations

from dataclasses import dataclass

from soop_summary.submissions import SubmitService
from soop_summary.telegram_commands import parse_command
from typing import Protocol

from soop_summary.job_workflow import JobWorkflow
from soop_summary.watch_service import WatchRepository, WatchService


@dataclass(frozen=True)
class TelegramOutboundMessage:
    chat_id: int
    text: str


class RecordingTelegramClient:
    def __init__(self) -> None:
        self.messages: list[TelegramOutboundMessage] = []

    def send_message(self, chat_id: int, text: str) -> None:
        self.messages.append(TelegramOutboundMessage(chat_id=chat_id, text=text))


class TelegramSender(Protocol):
    def send_message(self, chat_id: int, text: str) -> None:
        raise NotImplementedError


class TelegramNotifier:
    def __init__(self, telegram: TelegramSender) -> None:
        self._telegram = telegram

    def notify(self, chat_id: int, text: str) -> None:
        self._telegram.send_message(chat_id=chat_id, text=text)


class TelegramBotService:
    def __init__(
        self,
        watch_service: WatchService,
        submit_service: SubmitService,
        telegram: TelegramSender,
        watch_repository: WatchRepository,
        job_workflow: JobWorkflow | None = None,
        allowed_chat_ids: set[int] | None = None,
    ) -> None:
        self._watch_service = watch_service
        self._submit_service = submit_service
        self._telegram = telegram
        self._watch_repository = watch_repository
        self._job_workflow = job_workflow or JobWorkflow(submit_service.repository)
        self._allowed_chat_ids = allowed_chat_ids

    def handle_text(self, chat_id: int, text: str) -> None:
        if self._allowed_chat_ids is not None and chat_id not in self._allowed_chat_ids:
            return

        command = parse_command(text)

        if command.name == "watch":
            self._handle_watch(chat_id, command.args)
            return

        if command.name == "submit":
            self._handle_submit(chat_id, command.args)
            return

        if command.name == "status":
            self._handle_status(chat_id)
            return

        if command.name == "jobs":
            self._handle_jobs(chat_id)
            return

        if command.name == "attach_media":
            self._handle_attach_media(chat_id, command.args)
            return

        self._telegram.send_message(
            chat_id,
            "Unknown command. Use /watch <broadcaster_id>, /status, /submit <vod_url>, /attach_media <job_id> <path>, or /jobs.",
        )

    def _handle_watch(self, chat_id: int, args: list[str]) -> None:
        if not args:
            self._telegram.send_message(chat_id, "Usage: /watch <broadcaster_id>")
            return

        broadcaster_id = args[0]
        self._watch_service.watch(chat_id=chat_id, broadcaster_id=broadcaster_id)
        self._telegram.send_message(chat_id, f"Watching {broadcaster_id}. I will notify you after it goes live and then offline.")

    def _handle_submit(self, chat_id: int, args: list[str]) -> None:
        if not args:
            self._telegram.send_message(chat_id, "Usage: /submit <vod_url>")
            return

        try:
            job = self._submit_service.submit(chat_id=chat_id, vod_url=args[0])
        except ValueError as exc:
            self._telegram.send_message(chat_id, str(exc))
            return

        self._telegram.send_message(chat_id, f"Queued summary job #{job.id}.")

    def _handle_status(self, chat_id: int) -> None:
        sessions = [
            session
            for session in self._watch_repository.list_all()
            if session.chat_id == chat_id
        ]
        if not sessions:
            self._telegram.send_message(chat_id, "No watch sessions.")
            return

        lines = [
            f"- {session.broadcaster_id}: {session.state}"
            for session in sessions
        ]
        self._telegram.send_message(chat_id, "Watch sessions:\n" + "\n".join(lines))

    def _handle_jobs(self, chat_id: int) -> None:
        jobs = [
            job
            for job in self._submit_service.list_jobs()
            if job.chat_id == chat_id
        ]
        if not jobs:
            self._telegram.send_message(chat_id, "No jobs.")
            return

        lines = [f"- #{job.id}: {job.status} {job.vod_url}" for job in jobs]
        self._telegram.send_message(chat_id, "Jobs:\n" + "\n".join(lines))

    def _handle_attach_media(self, chat_id: int, args: list[str]) -> None:
        if len(args) < 2:
            self._telegram.send_message(chat_id, "Usage: /attach_media <job_id> <local_media_path>")
            return

        try:
            job_id = int(args[0])
            media_path = " ".join(args[1:])
            existing_job = self._find_job(job_id)
            if existing_job.chat_id != chat_id:
                self._telegram.send_message(chat_id, f"Job #{existing_job.id} belongs to another chat.")
                return
            job = self._job_workflow.attach_media(job_id=job_id, media_path=media_path)
        except ValueError as exc:
            self._telegram.send_message(chat_id, str(exc))
            return

        self._telegram.send_message(chat_id, f"Job #{job.id} is {job.status}: {job.media_path}")

    def _find_job(self, job_id: int):
        for job in self._submit_service.list_jobs():
            if job.id == job_id:
                return job
        raise ValueError(f"Job #{job_id} was not found.")
