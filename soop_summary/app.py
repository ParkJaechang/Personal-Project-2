from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from soop_summary.config import AppConfig
from soop_summary.persistence import JsonJobRepository, JsonWatchRepository
from soop_summary.soop_status import SoopStatusProvider
from soop_summary.submissions import SubmitService
from soop_summary.telegram_bot import TelegramBotService, TelegramNotifier, TelegramSender
from soop_summary.telegram_transport import TelegramApiClient, TelegramLongPoller
from soop_summary.watch_service import StatusProvider, WatchService


class Poller(Protocol):
    def poll_once(self) -> None:
        raise NotImplementedError


class NoopPoller:
    def poll_once(self) -> None:
        return None


@dataclass(frozen=True)
class AppComponents:
    bot: TelegramBotService
    telegram_poller: Poller
    watch_service: WatchService


def build_components(
    config: AppConfig,
    telegram: TelegramSender | None = None,
    status_provider: StatusProvider | None = None,
) -> AppComponents:
    watch_repository = JsonWatchRepository(config.state_dir / "watches.json")
    job_repository = JsonJobRepository(config.state_dir / "jobs.json")

    telegram_client = telegram or TelegramApiClient(config.telegram_bot_token)
    watch_service = WatchService(
        repository=watch_repository,
        status_provider=status_provider or SoopStatusProvider(),
        notifier=TelegramNotifier(telegram_client),
    )
    submit_service = SubmitService(repository=job_repository)
    bot = TelegramBotService(
        watch_service=watch_service,
        submit_service=submit_service,
        telegram=telegram_client,
        watch_repository=watch_repository,
        allowed_chat_ids=config.allowed_chat_ids,
    )
    telegram_poller: Poller
    if hasattr(telegram_client, "get_updates"):
        telegram_poller = TelegramLongPoller(
            gateway=telegram_client,
            handler=bot,
            timeout_seconds=config.poll_timeout_seconds,
        )
    else:
        telegram_poller = NoopPoller()

    return AppComponents(
        bot=bot,
        telegram_poller=telegram_poller,
        watch_service=watch_service,
    )


def run_once(components: AppComponents) -> None:
    components.telegram_poller.poll_once()
    components.watch_service.poll_once()
