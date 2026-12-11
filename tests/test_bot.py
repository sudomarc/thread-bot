import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import bot


class BotUnitTests(unittest.TestCase):
    def test_nvidia_chat_json_mode_sends_response_format(self):
        mock_response = MagicMock(status_code=200)
        mock_response.json.return_value = {"choices": [{"message": {"content": '{"ok": true}'}}]}
        with patch.object(bot, "NVIDIA_API_KEY", "test-key"), \
             patch.object(bot, "request_with_retries", return_value=mock_response) as mocked:
            result = bot.nvidia_chat_json("prompt")
        self.assertEqual(result, '{"ok": true}')
        sent_payload = mocked.call_args.kwargs["json"]
        self.assertEqual(mocked.call_args.args[1], "https://integrate.api.nvidia.com/v1/chat/completions")
        self.assertEqual(sent_payload["response_format"], {"type": "json_object"})
        self.assertEqual(sent_payload["temperature"], 0.4)
        self.assertFalse(sent_payload["stream"])
        self.assertEqual(mocked.call_args.kwargs["headers"]["Accept"], "application/json")
        self.assertEqual(mocked.call_args.kwargs["retries"], 1)
        self.assertEqual(
            mocked.call_args.kwargs["timeout"],
            (bot.NVIDIA_CONNECT_TIMEOUT_SECONDS, bot.NVIDIA_DEFAULT_READ_TIMEOUT_SECONDS),
        )
        self.assertEqual(bot.NVIDIA_DEFAULT_READ_TIMEOUT_SECONDS, 180)
        self.assertEqual(bot.NVIDIA_TRANSPORT_ATTEMPTS, 2)

    def test_nvidia_chat_plain_mode_omits_response_format(self):
        mock_response = MagicMock(status_code=200)
        mock_response.json.return_value = {"choices": [{"message": {"content": "plain text"}}]}
        with patch.object(bot, "NVIDIA_API_KEY", "test-key"), \
             patch.object(bot, "request_with_retries", return_value=mock_response) as mocked:
            bot.nvidia_chat("prompt")
        sent_payload = mocked.call_args.kwargs["json"]
        self.assertNotIn("response_format", sent_payload)
        self.assertEqual(sent_payload["temperature"], 0.85)

    def test_default_nvidia_model_chain_uses_requested_nemotron_models(self):
        self.assertEqual(
            bot.DEFAULT_NVIDIA_MODEL,
            "nvidia/nemotron-3-ultra-550b-a55b",
        )
        self.assertEqual(
            bot.DEFAULT_NVIDIA_FALLBACK_MODELS,
            (
                "nvidia/nemotron-3.5-super-vl-120b-a12b",
                "nvidia/nemotron-3.5-lightning-30b-a3b",
            ),
        )

    def test_nvidia_chat_uses_requested_nemotron_chain_in_order(self):
        retired = MagicMock(status_code=410, text="model unavailable")
        accepted = MagicMock(status_code=200)
        accepted.json.return_value = {"choices": [{"message": {"content": '{"ok": true}'}}]}
        expected_models = (
            "nvidia/nemotron-3-ultra-550b-a55b",
            "nvidia/nemotron-3.5-super-vl-120b-a12b",
            "nvidia/nemotron-3.5-lightning-30b-a3b",
        )
        with patch.object(bot, "NVIDIA_API_KEY", "test-key"), \
             patch.object(bot, "NVIDIA_MODEL", bot.DEFAULT_NVIDIA_MODEL), \
             patch.object(bot, "NVIDIA_FALLBACK_MODELS", bot.DEFAULT_NVIDIA_FALLBACK_MODELS), \
             patch.object(bot, "request_with_retries", side_effect=[retired, retired, accepted]) as mocked:
            result = bot.nvidia_chat_json("prompt")
        self.assertEqual(result, '{"ok": true}')
        self.assertEqual(
            tuple(call.kwargs["json"]["model"] for call in mocked.call_args_list),
            expected_models,
        )

    def test_nvidia_chat_fails_fast_for_authentication_and_billing_errors(self):
        for status_code, expected_message in ((401, "verify NVIDIA_API_KEY"), (402, "credits")):
            with self.subTest(status_code=status_code):
                failure = MagicMock(status_code=status_code, text='{"error":{"message":"account error"}}')
                with patch.object(bot, "NVIDIA_API_KEY", "test-key"), patch.object(bot, "NVIDIA_MODEL", "z-ai/glm-5.3-flash"), patch.object(bot, "NVIDIA_FALLBACK_MODELS", ("fallback-one", "fallback-two")), patch.object(bot, "request_with_retries", return_value=failure) as mocked:
                    with self.assertRaisesRegex(RuntimeError, expected_message):
                        bot.nvidia_chat_json("prompt")
                self.assertEqual(mocked.call_count, 1)

    def test_nvidia_chat_falls_back_when_primary_model_is_retired(self):
        retired = MagicMock(status_code=410, text='{"detail":"model has reached end of life"}')
        accepted = MagicMock(status_code=200)
        accepted.json.return_value = {"choices": [{"message": {"content": '{"ok": true}'}}]}
        with patch.object(bot, "NVIDIA_API_KEY", "test-key"), patch.object(bot, "NVIDIA_MODEL", "nvidia/retired-model"), patch.object(bot, "NVIDIA_FALLBACK_MODELS", (bot.DEFAULT_NVIDIA_FALLBACK_MODELS[0],)), patch.object(bot, "request_with_retries", side_effect=[retired, accepted]) as mocked:
            result = bot.nvidia_chat_json("prompt")
        self.assertEqual(result, '{"ok": true}')
        self.assertEqual(mocked.call_count, 2)
        self.assertEqual(mocked.call_args_list[0].kwargs["json"]["model"], "nvidia/retired-model")
        self.assertEqual(mocked.call_args_list[1].kwargs["json"]["model"], bot.DEFAULT_NVIDIA_FALLBACK_MODELS[0])

    def test_nvidia_chat_json_mode_falls_back_on_400(self):
        rejected = MagicMock(status_code=400, text="response_format not supported")
        accepted = MagicMock(status_code=200)
        accepted.json.return_value = {"choices": [{"message": {"content": '{"ok": true}'}}]}
        with patch.object(bot, "NVIDIA_API_KEY", "test-key"), \
             patch.object(bot, "request_with_retries", side_effect=[rejected, accepted]) as mocked:
            result = bot.nvidia_chat_json("prompt")
        self.assertEqual(result, '{"ok": true}')
        self.assertEqual(mocked.call_count, 2)
        self.assertNotIn("response_format", mocked.call_args_list[1].kwargs["json"])

    def test_nvidia_chat_falls_back_when_primary_content_is_empty(self):
        empty = MagicMock(status_code=200)
        empty.json.return_value = {"model": "z-ai/glm-5.3-flash", "choices": [{"message": {"content": ""}}]}
        accepted = MagicMock(status_code=200)
        accepted.json.return_value = {"model": "minimaxai/minimax-m3.1-flash", "choices": [{"message": {"content": '{"ok": true}'}}]}
        with patch.object(bot, "NVIDIA_API_KEY", "test-key"), \
             patch.object(bot, "NVIDIA_MODEL", "z-ai/glm-5.3-flash"), \
             patch.object(bot, "NVIDIA_FALLBACK_MODELS", ("minimaxai/minimax-m3.1-flash",)), \
             patch.object(bot, "request_with_retries", side_effect=[empty, accepted]) as mocked:
            result = bot.nvidia_chat_json("prompt")
        self.assertEqual(result, '{"ok": true}')
        self.assertEqual(mocked.call_count, 2)
        self.assertEqual(mocked.call_args_list[0].kwargs["json"]["model"], "z-ai/glm-5.3-flash")
        self.assertEqual(mocked.call_args_list[1].kwargs["json"]["model"], "minimaxai/minimax-m3.1-flash")

    def test_nvidia_chat_falls_back_on_primary_429_without_burning_http_retries(self):
        limited = MagicMock(status_code=429, text='{"error":{"message":"temporarily rate-limited"}}')
        accepted = MagicMock(status_code=200)
        accepted.json.return_value = {"model": "nvidia/llama-3.3-nemotron-super-49b-v1", "choices": [{"message": {"content": '{"ok": true}'}}]}
        with patch.object(bot, "NVIDIA_API_KEY", "test-key"), \
             patch.object(bot, "NVIDIA_MODEL", "z-ai/glm-5.3-flash"), \
             patch.object(bot, "NVIDIA_FALLBACK_MODELS", (
                 "minimaxai/minimax-m3.1-flash",
                 "nvidia/llama-3.3-nemotron-super-49b-v1",
             )), \
             patch.object(bot, "request_with_retries", side_effect=[limited, accepted]) as mocked:
            result = bot.nvidia_chat_json("prompt")
        self.assertEqual(result, '{"ok": true}')
        self.assertEqual(mocked.call_count, 2)
        self.assertEqual(mocked.call_args_list[0].kwargs["retryable_statuses"], set())
        self.assertEqual(mocked.call_args_list[1].kwargs["json"]["model"], "minimaxai/minimax-m3.1-flash")

    def test_nvidia_chat_falls_back_after_transport_failure(self):
        transport_error = RuntimeError(
            "Request failed after 4 attempts: HTTPSConnectionPool(host='integrate.api.nvidia.com')"
        )
        accepted = MagicMock(status_code=200)
        accepted.json.return_value = {
            "choices": [{"message": {"content": '{"ok": true}'}}]
        }
        with patch.object(bot, "NVIDIA_API_KEY", "test-key"), \
             patch.object(bot, "NVIDIA_MODEL", "z-ai/glm-5.3-flash"), \
             patch.object(bot, "NVIDIA_FALLBACK_MODELS", (
                 "minimaxai/minimax-m3.1-flash",
             )), \
             patch.object(bot.time, "sleep") as sleep_mock, \
             patch.object(bot, "request_with_retries", side_effect=[transport_error, transport_error, accepted]) as mocked:
            result = bot.nvidia_chat_json("prompt")
        self.assertEqual(result, '{"ok": true}')
        sleep_mock.assert_called_once_with(bot.NVIDIA_TRANSPORT_BACKOFF_SECONDS)
        self.assertEqual(mocked.call_count, 3)
        self.assertEqual(mocked.call_args_list[1].kwargs["json"]["model"], "z-ai/glm-5.3-flash")
        self.assertEqual(
            mocked.call_args_list[2].kwargs["json"]["model"],
            "minimaxai/minimax-m3.1-flash",
        )

    def test_nvidia_chat_retries_transport_failure_during_json_mode_compatibility_retry(self):
        rejected = MagicMock(status_code=400, text="response_format not supported")
        transport_error = RuntimeError(
            "Request failed after 1 attempts: HTTPSConnectionPool(host='integrate.api.nvidia.com')"
        )
        accepted = MagicMock(status_code=200)
        accepted.json.return_value = {
            "choices": [{"message": {"content": '{"ok": true}'}}]
        }
        with patch.object(bot, "NVIDIA_API_KEY", "test-key"), \
             patch.object(bot, "NVIDIA_MODEL", "z-ai/glm-5.3-flash"), \
             patch.object(bot, "NVIDIA_FALLBACK_MODELS", (
                 "minimaxai/minimax-m3.1-flash",
             )), \
             patch.object(bot.time, "sleep") as sleep_mock, \
             patch.object(bot, "request_with_retries", side_effect=[rejected, transport_error, accepted]) as mocked:
            result = bot.nvidia_chat_json("prompt")
        self.assertEqual(result, '{"ok": true}')
        self.assertEqual(mocked.call_count, 3)
        self.assertEqual(mocked.call_args_list[1].kwargs["json"]["model"], "z-ai/glm-5.3-flash")
        self.assertEqual(mocked.call_args_list[2].kwargs["json"]["model"], "z-ai/glm-5.3-flash")
        sleep_mock.assert_called_once_with(bot.NVIDIA_TRANSPORT_BACKOFF_SECONDS)

    def test_nvidia_chat_retries_transport_failure_on_fallback_model(self):
        retired = MagicMock(status_code=410, text="model retired")
        transport_error = RuntimeError(
            "Request failed after 1 attempts: HTTPSConnectionPool(host='integrate.api.nvidia.com')"
        )
        accepted = MagicMock(status_code=200)
        accepted.json.return_value = {
            "choices": [{"message": {"content": '{"ok": true}'}}]
        }
        with patch.object(bot, "NVIDIA_API_KEY", "test-key"), \
             patch.object(bot, "NVIDIA_MODEL", "z-ai/glm-5.3-flash"), \
             patch.object(bot, "NVIDIA_FALLBACK_MODELS", ("minimaxai/minimax-m3.1-flash",)), \
             patch.object(bot.time, "sleep") as sleep_mock, \
             patch.object(bot, "request_with_retries", side_effect=[retired, transport_error, accepted]) as mocked:
            result = bot.nvidia_chat_json("prompt")
        self.assertEqual(result, '{"ok": true}')
        self.assertEqual(mocked.call_count, 3)
        self.assertEqual(
            mocked.call_args_list[1].kwargs["json"]["model"],
            "minimaxai/minimax-m3.1-flash",
        )
        self.assertEqual(
            mocked.call_args_list[2].kwargs["json"]["model"],
            "minimaxai/minimax-m3.1-flash",
        )
        sleep_mock.assert_called_once_with(bot.NVIDIA_TRANSPORT_BACKOFF_SECONDS)

    def test_nvidia_chat_falls_back_after_invalid_response_envelope(self):
        malformed = MagicMock(status_code=200)
        malformed.json.side_effect = ValueError("invalid JSON")
        accepted = MagicMock(status_code=200)
        accepted.json.return_value = {
            "choices": [{"message": {"content": '{"ok": true}'}}]
        }
        with patch.object(bot, "NVIDIA_API_KEY", "test-key"), \
             patch.object(bot, "NVIDIA_MODEL", "z-ai/glm-5.3-flash"), \
             patch.object(bot, "NVIDIA_FALLBACK_MODELS", (
                 "minimaxai/minimax-m3.1-flash",
             )), \
             patch.object(bot, "request_with_retries", side_effect=[malformed, accepted]) as mocked:
            result = bot.nvidia_chat_json("prompt")
        self.assertEqual(result, '{"ok": true}')
        self.assertEqual(mocked.call_count, 2)

    def test_nvidia_chat_skips_rate_limited_fallback_and_tries_next_model(self):
        empty = MagicMock(status_code=200)
        empty.json.return_value = {"model": "z-ai/glm-5.3-flash", "choices": [{"message": {"content": ""}}]}
        limited = MagicMock(status_code=429, text='{"error":{"message":"temporarily rate-limited"}}')
        accepted = MagicMock(status_code=200)
        accepted.json.return_value = {"model": "nvidia/llama-3.3-nemotron-super-49b-v1", "choices": [{"message": {"content": '{"ok": true}'}}]}
        with patch.object(bot, "NVIDIA_API_KEY", "test-key"), \
             patch.object(bot, "NVIDIA_MODEL", "z-ai/glm-5.3-flash"), \
             patch.object(bot, "NVIDIA_FALLBACK_MODELS", (
                 "minimaxai/minimax-m3.1-flash",
                 "nvidia/llama-3.3-nemotron-super-49b-v1",
             )), \
             patch.object(bot, "request_with_retries", side_effect=[empty, limited, accepted]) as mocked:
            result = bot.nvidia_chat_json("prompt")
        self.assertEqual(result, '{"ok": true}')
        self.assertEqual(mocked.call_count, 3)
        self.assertEqual(mocked.call_args_list[1].kwargs["json"]["model"], "minimaxai/minimax-m3.1-flash")
        self.assertEqual(mocked.call_args_list[2].kwargs["json"]["model"], "nvidia/llama-3.3-nemotron-super-49b-v1")

    def test_clean_text_preserves_unicode(self):
        text = bot.clean_text("Take-Two’s GTA 6 — c’est réel.\x00")
        self.assertIn("’", text)
        self.assertIn("—", text)
        self.assertNotIn("\x00", text)

    def test_canonicalize_url_removes_tracking(self):
        self.assertEqual(
            bot.canonicalize_url("HTTPS://Example.COM/a/?utm_source=x&b=2&fbclid=y#frag"),
            "https://example.com/a?b=2",
        )

    def test_parse_posts_keeps_keywords_and_sequence(self):
        raw = """POST 1
Headline one
A short post.
KEYWORDS: one, two
TOPIC_TAG: current_news
SOURCE: NEWS 1

POST 2
Headline two
Another short post.
KEYWORDS: three
TOPIC_TAG: imposter_syndrome
SOURCE: NONE

POST 3
Headline three
Third post.
KEYWORDS: four
TOPIC_TAG: current_news
SOURCE: NEWS 3
"""
        with patch.object(bot, "TOTAL_POSTS", 3):
            posts = bot.parse_posts(raw)
        self.assertEqual([p["number"] for p in posts], [1, 2, 3])
        self.assertEqual(posts[0]["keywords"], ["one", "two"])

    def test_validate_rejects_duplicate_source(self):
        articles = [{"category": "gaming"}, {"category": "technology"}, {"category": "cybersecurity"}]
        posts = [
            {"number": 1, "body": "one", "title": "one", "source": "NEWS 1", "topic_tag": "current_news"},
            {"number": 2, "body": "two", "title": "two", "source": "NEWS 1", "topic_tag": "current_news"},
            {"number": 3, "body": "three", "title": "three", "source": "NEWS 3", "topic_tag": "current_news"},
        ]
        with patch.object(bot, "TOTAL_POSTS", 3):
            with self.assertRaisesRegex(ValueError, "Source reused"):
                bot.validate_posts(posts, articles)

    def test_validate_requires_gaming_source(self):
        articles = [
            {"category": "cybersecurity"},
            {"category": "technology"},
            {"category": "gaming"},
        ]
        posts = [
            {"number": 1, "body": "one", "title": "one", "source": "NEWS 1", "topic_tag": "current_news"},
            {"number": 2, "body": "two", "title": "two", "source": "NEWS 2", "topic_tag": "current_news"},
            {"number": 3, "body": "three", "title": "three", "source": "NEWS 1", "topic_tag": "current_news"},
        ]
        with patch.object(bot, "TOTAL_POSTS", 3):
            with self.assertRaises(ValueError):
                bot.validate_posts(posts, articles)

    def test_default_state_includes_strategy_diversity_fields(self):
        state = bot.default_state()
        self.assertEqual(state["schema_version"], 2)
        self.assertEqual(state["recent_post_types"], [])
        self.assertEqual(state["recent_engagement_patterns"], [])

    def test_state_save_is_atomic_and_preserves_schema(self):
        state = bot.default_state()
        with tempfile.TemporaryDirectory() as directory:
            old_path = bot.STATE_FILE_PATH
            bot.STATE_FILE_PATH = os.path.join(directory, "history.json")
            try:
                bot.save_state(state)
                loaded = bot.load_state()
                self.assertTrue(loaded["last_run_at"])
                self.assertEqual(loaded["schema_version"], 2)
                self.assertEqual(loaded["recent_post_types"], [])
                self.assertEqual(loaded["recent_engagement_patterns"], [])
                self.assertTrue(os.path.exists(bot.STATE_FILE_PATH))
            finally:
                bot.STATE_FILE_PATH = old_path

    def test_state_save_caps_strategy_diversity_history(self):
        state = bot.default_state()
        state["recent_post_types"] = [f"type-{i}" for i in range(25)]
        state["recent_engagement_patterns"] = [f"pattern-{i}" for i in range(25)]
        with tempfile.TemporaryDirectory() as directory:
            old_path = bot.STATE_FILE_PATH
            bot.STATE_FILE_PATH = os.path.join(directory, "history.json")
            try:
                bot.save_state(state)
                self.assertEqual(len(state["recent_post_types"]), bot.MAX_HISTORY_POST_TYPES)
                self.assertEqual(len(state["recent_engagement_patterns"]), bot.MAX_HISTORY_ENGAGEMENT_PATTERNS)
                self.assertEqual(state["recent_post_types"][-1], "type-24")
                self.assertEqual(state["recent_engagement_patterns"][-1], "pattern-24")
            finally:
                bot.STATE_FILE_PATH = old_path

    def test_write_report_contains_only_used_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            old_report = bot.REPORT_FILE_PATH
            old_sources = bot.SOURCES_FILE_PATH
            bot.REPORT_FILE_PATH = os.path.join(directory, "latest_threads.txt")
            bot.SOURCES_FILE_PATH = os.path.join(directory, "latest_sources.txt")
            try:
                bot.write_report(
                    "post",
                    [{
                        "category": "gaming",
                        "published": "2026-09-03T00:00:00Z",
                        "source": "Example",
                        "title": "Title",
                        "url": "https://example.com",
                    }],
                )
                with open(bot.SOURCES_FILE_PATH, encoding="utf-8") as handle:
                    self.assertIn("SOURCE 1 | gaming", handle.read())
            finally:
                bot.REPORT_FILE_PATH = old_report
                bot.SOURCES_FILE_PATH = old_sources

    def test_email_uses_utf8(self):
        self.assertEqual(bot.MIMEText("é — ", "plain", "utf-8").get_content_charset(), "utf-8")

    def test_workflow_runs_tests_on_main_push(self):
        with open(os.path.join(os.path.dirname(__file__), "..", ".github", "workflows", "thread-bot.yml"), encoding="utf-8") as handle:
            workflow = handle.read()
        self.assertIn("test:\n    # Every pull request and main push must execute the repository verification.", workflow)
        self.assertNotIn("if: github.event_name != 'push' || contains(github.event.head_commit.message, '[run-bot]')", workflow)
        self.assertIn("if: github.event_name == 'schedule' || github.event_name == 'workflow_dispatch' || (github.event_name == 'push' && contains(github.event.head_commit.message, '[run-bot]'))", workflow)
        self.assertIn("NVIDIA_MODEL: nvidia/nemotron-3-ultra-550b-a55b", workflow)
        self.assertIn("NVIDIA_FALLBACK_MODELS: nvidia/nemotron-3.5-super-vl-120b-a12b,nvidia/nemotron-3.5-lightning-30b-a3b", workflow)
        self.assertNotIn("vars.NVIDIA_MODEL", workflow)
        self.assertNotIn("vars.NVIDIA_FALLBACK_MODELS", workflow)
        self.assertIn("group: thread-bot-${{ github.event_name == 'pull_request' && format('pr-{0}', github.event.pull_request.number) || 'main' }}", workflow)
        self.assertIn("cancel-in-progress: ${{ github.event_name == 'pull_request' }}", workflow)

    def _save_and_return(self, state):
        with tempfile.TemporaryDirectory() as directory:
            old_path = bot.STATE_FILE_PATH
            bot.STATE_FILE_PATH = os.path.join(directory, "history.json")
            try:
                bot.save_state(state)
            finally:
                bot.STATE_FILE_PATH = old_path
        return state

    def test_state_save_preserves_repeats_in_sequence_history(self):
        state = bot.default_state()
        state["recent_post_types"] = ["EXPERIENCE", "RELATABLE", "EXPERIENCE"]
        state["recent_engagement_patterns"] = ["POSITION", "OPEN_QUESTION", "POSITION"]
        self._save_and_return(state)
        self.assertEqual(state["recent_post_types"], ["EXPERIENCE", "RELATABLE", "EXPERIENCE"])
        self.assertEqual(state["recent_engagement_patterns"], ["POSITION", "OPEN_QUESTION", "POSITION"])

    def test_state_save_dedup_keeps_latest_occurrence_for_set_history(self):
        state = bot.default_state()
        state["recent_relatable_topic_tags"] = ["a", "b", "a"]
        state["recent_post_titles"] = ["one", "two", "one"]
        state["seen_article_urls"] = ["u1", "u2", "u1"]
        self._save_and_return(state)
        self.assertEqual(state["recent_relatable_topic_tags"], ["b", "a"])
        self.assertEqual(state["recent_post_titles"], ["two", "one"])
        self.assertEqual(state["seen_article_urls"], ["u2", "u1"])


if __name__ == "__main__":
    unittest.main()
