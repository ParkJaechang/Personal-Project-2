from unittest import TestCase

from soop_summary.summarization import OllamaSummarizer
from soop_summary.transcription import Transcript, TranscriptSegment


class SummarizationTests(TestCase):
    def test_ollama_summarizer_parses_json_response(self):
        calls = []

        def request_json(url, payload):
            calls.append((url, payload))
            return {
                "response": """
                {
                  "title": "Test stream",
                  "summary": "A concise summary.",
                  "timeline": [
                    {
                      "start_seconds": 0,
                      "title": "Opening",
                      "description": "The stream starts."
                    }
                  ]
                }
                """
            }

        summarizer = OllamaSummarizer(
            model="qwen-test",
            endpoint="http://ollama.test/api/generate",
            request_json=request_json,
        )

        summary = summarizer.summarize(
            Transcript(
                segments=[
                    TranscriptSegment(start_seconds=0.0, end_seconds=1.0, text="hello"),
                ]
            )
        )

        self.assertEqual(summary.title, "Test stream")
        self.assertEqual(summary.timeline[0].title, "Opening")
        self.assertEqual(calls[0][0], "http://ollama.test/api/generate")
        self.assertEqual(calls[0][1]["model"], "qwen-test")

    def test_ollama_summarizer_falls_back_to_raw_text(self):
        summarizer = OllamaSummarizer(
            model="qwen-test",
            request_json=lambda url, payload: {"response": "plain summary"},
        )

        summary = summarizer.summarize(Transcript(segments=[]))

        self.assertEqual(summary.title, "Broadcast Summary")
        self.assertEqual(summary.summary, "plain summary")
        self.assertEqual(summary.timeline, [])
