import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from vosk.transcriber.cli import main


class BatchPathsTest(unittest.TestCase):
    def test_dotted_recordings_keep_distinct_subtitle_paths(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            inputs = root / "recordings"
            inputs.mkdir()
            outputs = root / "captions"
            names = ["lesson.01.wav", "lesson.02.wav", "summary.wav"]
            for name in names:
                (inputs / name).touch()
            argv = ["vosk-transcriber", "-i", str(inputs), "-o", str(outputs),
                    "-t", "srt", "--model", "unused"]
            with patch.object(sys, "argv", argv), patch(
                "vosk.transcriber.cli.Transcriber"
            ) as transcriber:
                main()
            tasks, = transcriber.return_value.process_task_list.call_args.args
            self.assertCountEqual(tasks, [
                (inputs / "lesson.01.wav", outputs / "lesson.01.srt"),
                (inputs / "lesson.02.wav", outputs / "lesson.02.srt"),
                (inputs / "summary.wav", outputs / "summary.srt"),
            ])
