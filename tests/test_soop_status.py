from unittest import TestCase

from soop_summary.soop_status import SoopStatusProvider


class SoopStatusProviderTests(TestCase):
    def test_detects_live_from_json_marker(self):
        provider = SoopStatusProvider(fetch_text=lambda url: '{"isLive": true}')

        self.assertEqual(provider.get_status("streamer123"), "live")

    def test_detects_offline_from_json_marker(self):
        provider = SoopStatusProvider(fetch_text=lambda url: '{"isLive": false}')

        self.assertEqual(provider.get_status("streamer123"), "offline")

    def test_unknown_when_fetch_fails(self):
        def fail(url):
            raise OSError("network down")

        provider = SoopStatusProvider(fetch_text=fail)

        self.assertEqual(provider.get_status("streamer123"), "unknown")

    def test_uses_broadcaster_channel_url(self):
        seen_urls = []

        def fetch(url):
            seen_urls.append(url)
            return '{"isLive": false}'

        provider = SoopStatusProvider(fetch_text=fetch)

        provider.get_status("streamer123")

        self.assertEqual(seen_urls, ["https://ch.sooplive.co.kr/streamer123"])
