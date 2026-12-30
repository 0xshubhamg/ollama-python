import asyncio
import json
import os
import unittest

os.environ["SCRAPER_API_KEY"] = "test-key"
import server


def ask(reply):
    server.ollama.chat = lambda **_: {"message": {"content": reply}}
    response = asyncio.run(server.get_llama_response("<p/>", "p"))
    return response.status_code, json.loads(response.body)


class ReplyShapes(unittest.TestCase):
    def test_plain_json(self):
        self.assertEqual(ask('{"a":1}'), (200, {"a": 1}))

    def test_json_fence(self):
        self.assertEqual(ask('```json\n{"a":1}\n```'), (200, {"a": 1}))

    def test_bare_fence_keeps_every_item(self):
        self.assertEqual(ask('```[{"a":1},{"a":2}]```'), (200, [{"a": 1}, {"a": 2}]))

    def test_words_around_the_fence(self):
        self.assertEqual(ask('Here:\n```json\n{"a":1}\n```\nDone'), (200, {"a": 1}))

    def test_not_json(self):
        self.assertEqual(ask("no idea")[0], 502)

    def test_key_comes_from_environment(self):
        self.assertEqual(server.API_KEY, "test-key")


if __name__ == "__main__":
    unittest.main()
