import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from vosk.transcriber.transcriber import Transcriber


class TranscriberAudioTest(unittest.TestCase):
    def test_local_ffmpeg_receives_apostrophe_filename_intact(self):
        args = SimpleNamespace(server=None, model=None, model_name=None, lang="en-us")
        recording = Path("Reader's Notes.wav")
        with patch("vosk.transcriber.transcriber.Model"), patch(
            "vosk.transcriber.transcriber.subprocess.Popen"
        ) as popen:
            Transcriber(args).resample_ffmpeg(recording)

        command = popen.call_args.args[0]
        self.assertEqual(command[command.index("-i") + 1], str(recording))


if __name__ == "__main__":
    unittest.main()
