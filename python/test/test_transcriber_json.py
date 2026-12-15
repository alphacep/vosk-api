import json
import unittest
from argparse import Namespace

from vosk.transcriber.transcriber import Transcriber


class TranscriberJsonTest(unittest.TestCase):
    def test_empty_word_list_preserves_text_without_a_monologue(self):
        transcriber = Transcriber(Namespace(server="ws://localhost:2700", output_type="json"))
        result = [
            {"text": "intro", "result": []},
            {"text": "hello", "result": [
                {"word": "hello", "start": 1.0, "end": 1.5, "conf": 0.9}
            ]},
            {"text": "", "result": []},
        ]

        output = json.loads(transcriber.format_result(result))

        self.assertEqual(output["text"], ["intro", "hello"])
        self.assertEqual(len(output["monologues"]), 1)
        monologue = output["monologues"][0]
        self.assertEqual((monologue["start"], monologue["end"]), (1.0, 1.5))
        self.assertEqual(monologue["terms"][0]["text"], "hello")

    def test_text_without_result_is_preserved(self):
        transcriber = Transcriber(Namespace(server="ws://localhost:2700", output_type="json"))

        output = json.loads(transcriber.format_result([{"text": "hello"}]))

        self.assertEqual(output["text"], ["hello"])
        self.assertEqual(output["monologues"], [])
