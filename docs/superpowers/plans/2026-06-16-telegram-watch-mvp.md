# Telegram Watch MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first tested domain slice for a Telegram-only SOOP broadcast end-alert and VOD-submission assistant.

**Architecture:** Keep transport and scraping outside the first slice. Implement pure Python core modules for command parsing, watch state transitions, and VOD job creation so later Telegram/SOOP adapters can call them.

**Tech Stack:** Python 3.14 standard library, `unittest`, Git.

---

## File Structure

- `README.md`: repository overview and quick start.
- `docs/project-brief.md`: context for another PC or future agent.
- `docs/backlog.md`: prioritized continuation list.
- `docs/superpowers/specs/2026-06-16-telegram-watch-mvp-design.md`: product design.
- `docs/superpowers/plans/2026-06-16-telegram-watch-mvp.md`: this implementation plan.
- `pyproject.toml`: package metadata.
- `soop_summary/__init__.py`: package export surface.
- `soop_summary/__main__.py`: tiny CLI smoke entry.
- `soop_summary/telegram_commands.py`: command parser.
- `soop_summary/watch_service.py`: watch state machine.
- `soop_summary/submissions.py`: VOD URL validation and job creation.
- `tests/test_telegram_commands.py`: parser tests.
- `tests/test_watch_service.py`: watch state tests.
- `tests/test_submissions.py`: submission tests.

### Task 1: Command Parsing

**Files:**
- Create: `tests/test_telegram_commands.py`
- Create: `soop_summary/telegram_commands.py`

- [ ] **Step 1: Write failing parser tests**

```python
from unittest import TestCase

from soop_summary.telegram_commands import parse_command


class TelegramCommandTests(TestCase):
    def test_watch_command_extracts_broadcaster_id(self):
        command = parse_command("/watch streamer123")

        self.assertEqual(command.name, "watch")
        self.assertEqual(command.args, ["streamer123"])

    def test_bare_soop_url_is_submit_command(self):
        command = parse_command("https://vod.sooplive.co.kr/player/123")

        self.assertEqual(command.name, "submit")
        self.assertEqual(command.args, ["https://vod.sooplive.co.kr/player/123"])
```

- [ ] **Step 2: Run failing parser tests**

Run: `python -m unittest tests.test_telegram_commands -v`

Expected: import failure because `soop_summary.telegram_commands` does not exist yet.

- [ ] **Step 3: Implement parser**

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Command:
    name: str
    args: list[str]
    raw: str


def parse_command(text: str) -> Command:
    raw = text.strip()
    if raw.startswith("http://") or raw.startswith("https://"):
        return Command("submit", [raw], raw)

    if not raw.startswith("/"):
        return Command("unknown", [], raw)

    parts = raw.split()
    name = parts[0].lstrip("/").split("@", 1)[0].lower()
    return Command(name, parts[1:], raw)
```

- [ ] **Step 4: Verify parser tests pass**

Run: `python -m unittest tests.test_telegram_commands -v`

Expected: two passing tests.

### Task 2: Watch State Machine

**Files:**
- Create: `tests/test_watch_service.py`
- Create: `soop_summary/watch_service.py`

- [ ] **Step 1: Write failing watch tests**

```python
from unittest import TestCase

from soop_summary.watch_service import MemoryWatchRepository, RecordingNotifier, WatchService


class FakeStatusProvider:
    def __init__(self, statuses):
        self.statuses = list(statuses)

    def get_status(self, broadcaster_id):
        return self.statuses.pop(0)


class WatchServiceTests(TestCase):
    def test_watch_registers_waiting_session(self):
        service = WatchService(MemoryWatchRepository(), FakeStatusProvider([]), RecordingNotifier())

        session = service.watch(chat_id=100, broadcaster_id="streamer123")

        self.assertEqual(session.state, "waiting_for_live")

    def test_notifies_after_live_to_offline_transition(self):
        notifier = RecordingNotifier()
        service = WatchService(
            MemoryWatchRepository(),
            FakeStatusProvider(["live", "offline"]),
            notifier,
        )
        service.watch(chat_id=100, broadcaster_id="streamer123")

        service.poll_once()
        service.poll_once()

        self.assertEqual(len(notifier.messages), 1)
        self.assertIn("streamer123", notifier.messages[0].text)

    def test_initial_offline_does_not_notify(self):
        notifier = RecordingNotifier()
        service = WatchService(
            MemoryWatchRepository(),
            FakeStatusProvider(["offline"]),
            notifier,
        )
        service.watch(chat_id=100, broadcaster_id="streamer123")

        service.poll_once()

        self.assertEqual(notifier.messages, [])
```

- [ ] **Step 2: Run failing watch tests**

Run: `python -m unittest tests.test_watch_service -v`

Expected: import failure because `soop_summary.watch_service` does not exist yet.

- [ ] **Step 3: Implement watch service**

Implement `WatchSession`, `Notification`, `MemoryWatchRepository`, `RecordingNotifier`, and `WatchService` with the state transitions described in the spec.

- [ ] **Step 4: Verify watch tests pass**

Run: `python -m unittest tests.test_watch_service -v`

Expected: three passing tests.

### Task 3: VOD Submission Jobs

**Files:**
- Create: `tests/test_submissions.py`
- Create: `soop_summary/submissions.py`

- [ ] **Step 1: Write failing submission tests**

```python
from unittest import TestCase

from soop_summary.submissions import SubmitService


class SubmissionTests(TestCase):
    def test_soop_vod_link_creates_queued_job(self):
        service = SubmitService()

        job = service.submit(chat_id=100, vod_url="https://vod.sooplive.co.kr/player/123")

        self.assertEqual(job.status, "queued")
        self.assertEqual(job.chat_id, 100)

    def test_non_soop_link_is_rejected(self):
        service = SubmitService()

        with self.assertRaises(ValueError):
            service.submit(chat_id=100, vod_url="https://example.com/video")
```

- [ ] **Step 2: Run failing submission tests**

Run: `python -m unittest tests.test_submissions -v`

Expected: import failure because `soop_summary.submissions` does not exist yet.

- [ ] **Step 3: Implement submission service**

Implement `Job` and `SubmitService`, accepting `sooplive.co.kr` and legacy `afreecatv.com` hosts.

- [ ] **Step 4: Verify all tests pass**

Run: `python -m unittest discover -s tests -v`

Expected: seven passing tests.

### Task 4: Local Handoff Commit

**Files:**
- Modify: all files above

- [ ] **Step 1: Review status**

Run: `git status -sb`

Expected: only intended project files are untracked or modified.

- [ ] **Step 2: Commit**

```powershell
git add README.md docs pyproject.toml soop_summary tests
git commit -m "Initial Telegram watch MVP"
```

Expected: one local commit on `master`.

### Task 5: GitHub Upload

**Files:**
- No code files

- [ ] **Step 1: Create remote repository**

Create repository `ParkJaechang/Personal-Project-2`. Use GitHub UI, GitHub CLI, or a repository-creation-capable token.

- [ ] **Step 2: Connect remote**

```powershell
git branch -M main
git remote add origin https://github.com/ParkJaechang/Personal-Project-2.git
git push -u origin main
```

Expected: local repository is uploaded to GitHub.
