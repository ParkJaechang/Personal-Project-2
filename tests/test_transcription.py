from unittest import TestCase

from soop_summary.transcription import FasterWhisperTranscriber, Transcript, TranscriptSegment


class FakeWhisperSegment:
    def __init__(self, start, end, text):
        self.start = start
        self.end = end
        self.text = text


class FakeWhisperModel:
    def transcribe(self, audio_path):
        return [
            FakeWhisperSegment(0.0, 1.5, " hello "),
            FakeWhisperSegment(1.5, 3.0, "world"),
        ], {"language": "ko"}


class TranscriptionTests(TestCase):
    def test_transcript_text_joins_segments(self):
        transcript = Transcript(
            segments=[
                TranscriptSegment(start_seconds=0.0, end_seconds=1.0, text="hello"),
                TranscriptSegment(start_seconds=1.0, end_seconds=2.0, text="world"),
            ]
        )

        self.assertEqual(transcript.text, "hello\nworld")

    def test_faster_whisper_transcriber_maps_segments(self):
        created_models = []

        def model_factory(model_name):
            created_models.append(model_name)
            return FakeWhisperModel()

        transcriber = FasterWhisperTranscriber(
            model_name="small",
            model_factory=model_factory,
        )

        transcript = transcriber.transcribe("audio.wav")

        self.assertEqual(created_models, ["small"])
        self.assertEqual(transcript.segments[0].text, "hello")
        self.assertEqual(transcript.segments[1].end_seconds, 3.0)
