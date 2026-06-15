from contextlib import redirect_stdout
from io import StringIO
from unittest import TestCase

from soop_summary.__main__ import main


class MainTests(TestCase):
    def test_parse_command_returns_success(self):
        with redirect_stdout(StringIO()):
            self.assertEqual(main(["parse", "/watch streamer123"]), 0)

    def test_unknown_cli_command_is_rejected(self):
        with redirect_stdout(StringIO()):
            self.assertEqual(main(["unknown"]), 2)
