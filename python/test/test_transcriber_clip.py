import asyncio
import shutil
import sys
import unittest
import wave
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from vosk.transcriber.cli import main
from vosk.transcriber.transcriber import Transcriber


class TranscriberClipTest(unittest.TestCase):
    def test_invalid_times_are_usage_errors(self):
        for option in ("--time_off", "--duration"):
            values = ["-1", "invalid", "nan", "inf", "1e20"]
            if option == "--duration":
                values.extend(["0", "0.000001"])
            for value in values:
                argv = ["vosk-transcriber", "--model", "unused", option, value]
                with self.subTest(option=option, value=value), patch.object(
                    sys, "argv", argv
                ), redirect_stderr(StringIO()) as stderr:
                    with self.assertRaises(SystemExit) as error:
                        main()
                    self.assertEqual(error.exception.code, 2)
                    self.assertIn(option, stderr.getvalue())

    @unittest.skipUnless(shutil.which("ffmpeg"), "requires ffmpeg")
    def test_local_and_server_receive_the_same_clip(self):
        async def read_async(transcriber, recording):
            proc = await transcriber.resample_ffmpeg_async(recording)
            data, _ = await proc.communicate()
            self.assertEqual(proc.returncode, 0)
            return data

        with TemporaryDirectory() as directory:
            recording = Path(directory) / "short recording.wav"
            first, middle, last = (bytes([n, 0]) * 4000 for n in (1, 2, 3))
            with wave.open(str(recording), "wb") as wav:
                wav.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
                wav.writeframes(first + middle + last)

            for options, expected in [
                ([], first + middle + last),
                (["--time_off", "0.25"], middle + last),
                (["--duration", "0.25"], first),
                (["-ss", "0.25", "-d", "0.25"], middle),
                (["--time-off", "0", "-d", "0.0000625"], first[:2]),
                (["-ss", "0.5", "-d", "1"], last),
            ]:
                argv = ["vosk-transcriber", "--server", "unused", "-i", str(recording)] + options
                with self.subTest(options=options), patch.object(sys, "argv", argv), patch.object(
                    Transcriber, "process_task_list", autospec=True
                ) as process:
                    main()
                    transcriber = process.call_args[0][0]
                    with transcriber.resample_ffmpeg(recording) as proc:
                        data, _ = proc.communicate()
                        self.assertEqual(proc.returncode, 0)
                    self.assertEqual(data, expected)
                    self.assertEqual(asyncio.run(read_async(transcriber, recording)), expected)
