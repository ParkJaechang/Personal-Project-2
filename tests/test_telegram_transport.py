from unittest import TestCase

from soop_summary.telegram_transport import (
    TelegramApiClient,
    TelegramLongPoller,
    TelegramMessage,
    TelegramUpdate,
)


class FakeRequester:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def __call__(self, method, url, payload):
        self.calls.append((method, url, payload))
        return self.responses.pop(0)


class RecordingHandler:
    def __init__(self):
        self.messages = []

    def handle_text(self, chat_id, text):
        self.messages.append((chat_id, text))


class FakeGateway:
    def __init__(self, updates):
        self.updates = list(updates)
        self.offsets = []

    def get_updates(self, offset=None, timeout_seconds=30):
        self.offsets.append(offset)
        return self.updates


class TelegramTransportTests(TestCase):
    def test_api_client_maps_updates_and_sends_messages(self):
        requester = FakeRequester(
            [
                {
                    "ok": True,
                    "result": [
                        {
                            "update_id": 10,
                            "message": {
                                "chat": {"id": 100},
                                "text": "/watch streamer123",
                            },
                        }
                    ],
                },
                {"ok": True, "result": {"message_id": 5}},
            ]
        )
        client = TelegramApiClient(
            token="token",
            base_url="https://api.telegram.test",
            request_json=requester,
        )

        updates = client.get_updates(offset=9, timeout_seconds=15)
        client.send_message(chat_id=100, text="hello")

        self.assertEqual(
            updates,
            [
                TelegramUpdate(
                    update_id=10,
                    message=TelegramMessage(chat_id=100, text="/watch streamer123"),
                )
            ],
        )
        self.assertEqual(
            requester.calls[0],
            (
                "POST",
                "https://api.telegram.test/bottoken/getUpdates",
                {"offset": 9, "timeout": 15},
            ),
        )
        self.assertEqual(requester.calls[1][2], {"chat_id": 100, "text": "hello"})

    def test_long_poller_dispatches_text_messages_and_advances_offset(self):
        handler = RecordingHandler()
        gateway = FakeGateway(
            [
                TelegramUpdate(
                    update_id=10,
                    message=TelegramMessage(chat_id=100, text="/watch streamer123"),
                ),
                TelegramUpdate(update_id=11, message=None),
            ]
        )
        poller = TelegramLongPoller(gateway=gateway, handler=handler)

        poller.poll_once()

        self.assertEqual(handler.messages, [(100, "/watch streamer123")])
        self.assertEqual(poller.next_offset, 12)
