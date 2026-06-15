from __future__ import annotations

from dataclasses import dataclass
from time import sleep as default_sleep
from typing import Protocol

from soop_summary.config import AppConfig
from soop_summary.job_workflow import JobWorkflow
from soop_summary.media_processing import FfmpegAudioExtractor
from soop_summary.persistence import JsonJobRepository, JsonWatchRepository
from soop_summary.processing import JobProcessor
from soop_summary.review_artifacts import MarkdownReviewWriter
from soop_summary.soop_status import SoopStatusProvider, ThrottledStatusProvider
from soop_summary.submissions import SubmitService
from soop_summary.summarization import OllamaSummarizer
from soop_summary.telegram_bot import TelegramBotService, TelegramNotifier, TelegramSender
from soop_summary.telegram_transport import TelegramApiClient, TelegramLongPoller
from soop_summary.transcription import FasterWhisperTranscriber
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
    effective_status_provider = status_provider or ThrottledStatusProvider(
        SoopStatusProvider(),
        min_interval_seconds=config.soop_status_min_interval_seconds,
    )
    watch_service = WatchService(
        repository=watch_repository,
        status_provider=effective_status_provider,
        notifier=TelegramNotifier(telegram_client),
    )
    submit_service = SubmitService(repository=job_repository)
    bot = TelegramBotService(
        watch_service=watch_service,
        submit_service=submit_service,
        telegram=telegram_client,
        watch_repository=watch_repository,
        job_workflow=JobWorkflow(job_repository),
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


def build_processor(config: AppConfig) -> JobProcessor:
    job_repository = JsonJobRepository(config.state_dir / "jobs.json")
    return JobProcessor(
        repository=job_repository,
        audio_extractor=FfmpegAudioExtractor(ffmpeg_path=config.ffmpeg_path),
        transcriber=FasterWhisperTranscriber(model_name=config.whisper_model),
        summarizer=OllamaSummarizer(
            model=config.ollama_model,
            endpoint=config.ollama_endpoint,
        ),
        review_writer=MarkdownReviewWriter(config.state_dir / "reviews"),
        audio_dir=config.state_dir / "audio",
    )


def run_once(components: AppComponents) -> None:
    components.telegram_poller.poll_once()
    components.watch_service.poll_once()


def process_once(processor: JobProcessor):
    return processor.process_next()


def run_loop(
    components: AppComponents,
    interval_seconds: int,
    sleep=default_sleep,
    max_iterations: int | None = None,
) -> None:
    iterations = 0
    while max_iterations is None or iterations < max_iterations:
        run_once(components)
        iterations += 1
        sleep(interval_seconds)
