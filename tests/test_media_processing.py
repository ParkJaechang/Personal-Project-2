from unittest import TestCase

from soop_summary.media_processing import FfmpegAudioExtractor, build_ffmpeg_audio_command


class RecordingRunner:
    def __init__(self):
        self.commands = []

    def __call__(self, command):
        self.commands.append(command)


class MediaProcessingTests(TestCase):
    def test_builds_ffmpeg_audio_command(self):
        command = build_ffmpeg_audio_command(
            input_path="C:/vods/123.mp4",
            output_path="C:/audio/123.wav",
        )

        self.assertEqual(
            command,
            [
                "ffmpeg",
                "-y",
                "-i",
                "C:/vods/123.mp4",
                "-vn",
                "-acodec",
                "pcm_s16le",
                "-ar",
                "16000",
                "-ac",
                "1",
                "C:/audio/123.wav",
            ],
        )

    def test_extractor_runs_command_and_returns_output_path(self):
        runner = RecordingRunner()
        extractor = FfmpegAudioExtractor(runner=runner)

        output_path = extractor.extract(
            input_path="C:/vods/123.mp4",
            output_path="C:/audio/123.wav",
        )

        self.assertEqual(output_path, "C:/audio/123.wav")
        self.assertEqual(runner.commands[0][0], "ffmpeg")
