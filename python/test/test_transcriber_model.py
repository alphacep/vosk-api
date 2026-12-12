import sys
import unittest
from unittest.mock import patch

from vosk.transcriber.cli import main
from vosk.transcriber.transcriber import Transcriber


class TranscriberModelTest(unittest.TestCase):
    def test_named_model_skips_language_check(self):
        argv = ["vosk-transcriber", "--input", __file__, "--model-name", "local-model"]
        with patch.object(sys, "argv", argv), patch(
            "vosk.transcriber.cli.requests.get"
        ) as catalog, patch("vosk.transcriber.transcriber.Model") as model, patch.object(
            Transcriber, "process_task_list"
        ):
            catalog.return_value.json.return_value = [{"lang": "fr"}]
            main()

        catalog.assert_not_called()
        model.assert_called_once_with(model_path=None, model_name="local-model", lang="en-us")

    def test_language_selection_still_rejects_unknown_language(self):
        argv = ["vosk-transcriber", "--input", __file__, "--lang", "unknown"]
        with patch.object(sys, "argv", argv), patch(
            "vosk.transcriber.cli.requests.get"
        ) as catalog:
            catalog.return_value.json.return_value = [{"lang": "fr"}]
            with self.assertRaises(SystemExit) as error:
                main()

        self.assertEqual(error.exception.code, 1)
