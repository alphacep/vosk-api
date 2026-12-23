import asyncio
import sys
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from vosk.transcriber.cli import main
from vosk.transcriber.transcriber import Transcriber


class TranscriberTasksTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        recording = Path(directory.name) / "recording.wav"
        recording.touch()
        self.argv = ["vosk-transcriber", "--input", str(recording)]

    def test_local_pool_size(self):
        for options, size in [([], None), (["--tasks", "1"], 1), (["-ts", "3"], 3)]:
            with self.subTest(options=options), patch.object(
                sys, "argv", self.argv + ["--model", "unused"] + options
            ), patch("vosk.transcriber.transcriber.Model"), patch(
                "vosk.transcriber.transcriber.Pool"
            ) as pool:
                main()
                pool.assert_called_once()
                self.assertEqual(pool.call_args[1].get("processes"), size)

    def test_server_worker_count(self):
        for options, count in [([], 10), (["--tasks", "2"], 2)]:
            calls = []

            async def worker(self):
                calls.append(asyncio.current_task())

            with self.subTest(options=options), patch.object(
                sys, "argv", self.argv + ["--server", "ws://localhost:2700"] + options
            ), patch.object(Transcriber, "server_worker", worker):
                main()
                self.assertEqual(len(set(calls)), count)

    def test_nonpositive_tasks_report_a_usage_error(self):
        for value in ["0", "-1"]:
            with self.subTest(value=value), patch.object(
                sys, "argv", self.argv + ["--server", "ws://localhost:2700", "--tasks", value]
            ), redirect_stderr(StringIO()) as stderr:
                with self.assertRaises(SystemExit) as error:
                    main()
                self.assertEqual(error.exception.code, 2)
                self.assertIn("--tasks", stderr.getvalue())

    def test_directory_input_queues_only_files(self):
        recording = Path(self.argv[-1])
        output = recording.parent / "transcripts"
        output.mkdir()
        with patch.object(
            sys, "argv", ["vosk-transcriber", "--input", str(recording.parent),
                          "--output", str(output), "--server", "ws://localhost:2700"]
        ), patch.object(Transcriber, "process_task_list") as process:
            main()
            process.assert_called_once_with([(recording, output / "recording.txt")])

    def test_directory_input_creates_nested_output_directory(self):
        recording = Path(self.argv[-1])
        output = recording.parent / "transcripts" / "new"
        with patch.object(
            sys, "argv", ["vosk-transcriber", "--input", str(recording.parent),
                          "--output", str(output), "--server", "ws://localhost:2700"]
        ), patch.object(Transcriber, "process_task_list") as process:
            process.side_effect = lambda tasks: self.assertTrue(output.is_dir())
            main()
            process.assert_called_once_with([(recording, output / "recording.txt")])

    def test_directory_input_rejects_file_as_output_directory(self):
        recording = Path(self.argv[-1])
        with patch.object(
            sys, "argv", ["vosk-transcriber", "--input", str(recording.parent),
                          "--output", str(recording), "--server", "ws://localhost:2700"]
        ), patch.object(Transcriber, "process_task_list") as process, redirect_stderr(StringIO()) as stderr:
            with self.assertRaises(SystemExit) as error:
                main()
            self.assertEqual(error.exception.code, 2)
            self.assertIn("--output", stderr.getvalue())
            process.assert_not_called()
