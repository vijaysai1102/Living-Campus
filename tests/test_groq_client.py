import unittest
from unittest.mock import MagicMock, patch

import ai.gemini_client as client


def _response(content: str):
    message = MagicMock()
    message.content = content
    choice = MagicMock()
    choice.message = message
    response = MagicMock()
    response.choices = [choice]
    return response


class GroqClientTests(unittest.TestCase):
    def setUp(self):
        self.calls = []

    def _fake_client(self, behaviour):
        fake = MagicMock()

        def create(**kwargs):
            self.calls.append(kwargs)
            return behaviour(kwargs)

        fake.chat.completions.create.side_effect = create
        return fake

    def test_reasoning_blocks_never_reach_the_player(self):
        parsed = client._parse_response('<think>The player seems upset.</think>{"reply": "Office hours are at 3."}')
        self.assertEqual(parsed["reply"], "Office hours are at 3.")

    def test_retired_primary_model_falls_back_to_production_model(self):
        def behaviour(kwargs):
            if kwargs["model"] == "qwen/retired-model":
                raise Exception("Error code: 404 - {'error': {'code': 'model_not_found'}}")
            return _response('{"reply": "Hello again."}')

        with patch.object(client, "GROQ_MODEL", "qwen/retired-model"), \
                patch.object(client, "GROQ_FALLBACK_MODEL", "openai/gpt-oss-120b"), \
                patch.object(client, "_get_client", return_value=self._fake_client(behaviour)):
            result = client.generate_response("prompt")
        self.assertEqual(result["reply"], "Hello again.")
        self.assertEqual([call["model"] for call in self.calls], ["qwen/retired-model", "openai/gpt-oss-120b"])

    def test_reasoning_settings_match_each_model_family(self):
        with patch.object(client, "_get_client", return_value=self._fake_client(lambda kwargs: _response('{"reply": "ok"}'))):
            with patch.object(client, "GROQ_MODEL", "qwen/qwen3.8-27b"):
                client.generate_response("prompt")
            with patch.object(client, "GROQ_MODEL", "openai/gpt-oss-120b"):
                client.generate_response("prompt")
        self.assertEqual(self.calls[0].get("reasoning_format"), "hidden")
        self.assertEqual(self.calls[1].get("reasoning_effort"), "low")
        self.assertNotIn("reasoning_format", self.calls[1])

    def test_every_model_missing_raises_a_clear_error(self):
        def behaviour(kwargs):
            raise Exception("The model does not exist")

        with patch.object(client, "GROQ_MODEL", "qwen/retired-model"), \
                patch.object(client, "GROQ_FALLBACK_MODEL", "openai/also-retired"), \
                patch.object(client, "_get_client", return_value=self._fake_client(behaviour)):
            with self.assertRaises(client.ModelNotFoundError):
                client.generate_response("prompt")


if __name__ == "__main__":
    unittest.main()
