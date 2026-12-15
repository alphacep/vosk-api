import sys
import unittest
from contextlib import redirect_stderr
from io import StringIO
from unittest.mock import patch

from vosk.transcriber.cli import main


class CliValidationTest(unittest.TestCase):
    def test_missing_input_message_names_the_path(self):
        argv = ["vosk-transcriber", "--model", "unused", "--input", "/no/such/file.wav"]
        with patch.object(sys, "argv", argv), self.assertLogs(level="INFO") as logs:
            with self.assertRaises(SystemExit):
                main()
        self.assertIn("/no/such/file.wav", "\n".join(logs.output))

    def test_unknown_output_type_is_a_usage_error(self):
        argv = ["vosk-transcriber", "--model", "unused", "--input", "x", "-t", "xml"]
        with patch.object(sys, "argv", argv), redirect_stderr(StringIO()):
            with self.assertRaises(SystemExit) as error:
                main()
        self.assertEqual(error.exception.code, 2)
