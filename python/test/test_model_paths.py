import unittest
from pathlib import Path
from unittest.mock import patch

from vosk import BatchModel, Model, SpkModel


class ModelPathTest(unittest.TestCase):
    def test_model_paths_are_passed_to_vosk_as_utf8(self):
        path = Path("models") / "français"
        for model, constructor in [
            (Model, "vosk_model_new"),
            (SpkModel, "vosk_spk_model_new"),
            (BatchModel, "vosk_batch_model_new"),
        ]:
            for value in (str(path), path):
                with self.subTest(model=model, value=value), patch("vosk._c") as api:
                    model(value)
                    getattr(api, constructor).assert_called_once_with(str(path).encode("utf-8"))
