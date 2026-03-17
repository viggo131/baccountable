"""
test_openai_service.py — Unit tests for the OpenAI question generator.
"""

import json
import pytest
from unittest.mock import MagicMock, patch

from src.openai_service import generate_morning_questions, FALLBACK_QUESTIONS


class TestFallback:
    def test_returns_fallback_when_no_key(self):
        questions = generate_morning_questions(api_key="")
        assert questions == FALLBACK_QUESTIONS

    def test_returns_exactly_two_questions(self):
        questions = generate_morning_questions(api_key="")
        assert len(questions) == 2

    def test_fallback_on_api_error(self):
        with patch("src.openai_service.OpenAI") as mock_openai:
            mock_openai.side_effect = Exception("Network error")
            questions = generate_morning_questions(api_key="sk-fake")
        assert questions == FALLBACK_QUESTIONS


class TestPromptConstruction:
    def test_calls_openai_with_valid_key(self):
        mock_response = MagicMock()
        mock_response.choices[0].message.content = json.dumps(
            ["What is your priority today?", "What will you avoid?"]
        )

        with patch("src.openai_service.OpenAI") as mock_openai_cls:
            mock_client = MagicMock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai_cls.return_value = mock_client

            questions = generate_morning_questions(
                api_key="sk-valid",
                history_summary={"completed": 4, "total": 5, "creature_health": 90},
            )

        assert len(questions) == 2
        assert "What is your priority today?" in questions

    def test_returns_fallback_on_bad_json(self):
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "Not valid JSON at all"

        with patch("src.openai_service.OpenAI") as mock_openai_cls:
            mock_client = MagicMock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai_cls.return_value = mock_client

            questions = generate_morning_questions(api_key="sk-valid")

        assert questions == FALLBACK_QUESTIONS

    def test_first_day_no_history(self):
        mock_response = MagicMock()
        mock_response.choices[0].message.content = json.dumps(
            ["Q1?", "Q2?"]
        )

        with patch("src.openai_service.OpenAI") as mock_openai_cls:
            mock_client = MagicMock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai_cls.return_value = mock_client

            questions = generate_morning_questions(api_key="sk-valid", history_summary=None)

        assert len(questions) == 2
