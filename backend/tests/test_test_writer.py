import pytest
from unittest.mock import MagicMock, patch
from backend.agents.test_writer import TestWriter
from backend.state.state import State

class TestTestWriter:
    @patch("backend.agents.test_writer.LLMClient")
    def test_test_writer(self, mock_llm_client_cls):
        mock_llm_instance = MagicMock()
        mock_llm_client_cls.return_value = mock_llm_instance

        mock_response = MagicMock()
        mock_response.tool_calls = []
        mock_response.content = "def test_foo(): assert True"
        mock_llm_instance.client.bind_tools.return_value.invoke.return_value = mock_response

        writer = TestWriter()
        state: State = {
            "task": "Write unit tests",
            "code": "def foo(): pass",
            "docs": "",
            "checklist": [],
            "messages": [],
            "error": "",
            "generated_files": []
        }

        result = writer.write_tests(state)
        assert "def test_foo()" in result["code"]
        assert "messages" in result

    @patch("backend.agents.test_writer.LLMClient")
    def test_test_writer_max_iterations(self, mock_llm_client_cls):
        mock_instance = MagicMock()
        mock_llm_client_cls.return_value = mock_instance
        mock_resp = MagicMock()
        mock_resp.tool_calls = [{"name": "unknown", "args": {}, "id": "1"}]
        mock_instance.client.bind_tools.return_value.invoke.return_value = mock_resp

        writer = TestWriter()
        state = State(task="Test", code="", docs="", checklist=[], messages=[], error="", generated_files=[])
        result = writer.write_tests(state)
        assert result["error"] == "Max tool iterations reached"
