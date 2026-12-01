import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from vosk.transcriber.cli import main
from vosk.transcriber.transcriber import Transcriber


class TranscriberServerTest(unittest.TestCase):
    def test_server_mode_does_not_initialize_a_local_model(self):
        server_calls = []

        async def process_on_server(transcriber, tasks):
            server_calls.append((transcriber.args.server, tasks))

        server = "ws://localhost:2700"
        with TemporaryDirectory() as directory:
            recording = Path(directory) / "recording.wav"
            recording.touch()
            argv = ["vosk-transcriber", "--server", server, "--input", str(recording)]
            with patch.object(sys, "argv", argv), patch.object(
                Transcriber, "process_task_list_server", process_on_server
            ), patch("vosk.transcriber.cli.requests.get") as catalog, patch(
                "vosk.transcriber.transcriber.Model"
            ) as model:
                catalog.return_value.json.return_value = [{"lang": "en-us"}]
                main()

            self.assertEqual(server_calls, [(server, [(recording, "")])])
            self.assertEqual((catalog.call_count, model.call_count), (0, 0))


if __name__ == "__main__":
    unittest.main()
