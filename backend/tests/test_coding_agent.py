import pytest
from unittest.mock import MagicMock, patch
from backend.agents.coding_agent import CodingAgent
from backend.state.state import State

class TestCodingAgent:
    @patch("backend.agents.coding_agent.LLMClient")
    def test_coding_agent(self, mock_llm_client_cls):
        mock_llm_instance = MagicMock()
        mock_llm_client_cls.return_value = mock_llm_instance
        
        mock_response = MagicMock()
        mock_response.tool_calls = []
        mock_response.content = "print('generated code')"
        mock_llm_instance.client.bind_tools.return_value.invoke.return_value = mock_response

        agent = CodingAgent()
        state: State = {
            "task": "Write a hello world script",
            "code": "",
            "docs": "",
            "checklist": [],
            "messages": [],
            "error": ""
        }

        result = agent.generate_code(state)
        assert result["code"] == "print('generated code')"
        assert "messages" in result

    @patch("backend.agents.coding_agent.LLMClient")
    def test_coding_agent_success(self, mock_llm_client_cls):
        mock_instance = MagicMock()
        mock_llm_client_cls.return_value = mock_instance
        mock_resp = MagicMock()
        mock_resp.tool_calls = []
        mock_resp.content = "def hello(): return 'world'"
        mock_instance.client.bind_tools.return_value.invoke.return_value = mock_resp

        agent = CodingAgent()
        state = State(task="Write hello", code="", docs="", checklist=[], messages=[], error="")
        result = agent.generate_code(state)
        assert result["code"] == "def hello(): return 'world'"
        assert "messages" in result

    @patch("backend.agents.coding_agent.LLMClient")
    def test_coding_agent_max_iterations(self, mock_llm_client_cls):
        mock_instance = MagicMock()
        mock_llm_client_cls.return_value = mock_instance
        mock_resp = MagicMock()
        mock_resp.tool_calls = [{"name": "unknown_tool", "args": {}, "id": "1"}]
        mock_instance.client.bind_tools.return_value.invoke.return_value = mock_resp

        agent = CodingAgent()
        state = State(task="Loop", code="", docs="", checklist=[], messages=[], error="")
        result = agent.generate_code(state)
        assert result["error"] == "Max tool iterations reached"

    @patch("backend.agents.coding_agent.LLMClient")
    def test_coding_agent_exception(self, mock_llm_client_cls):
        mock_instance = MagicMock()
        mock_llm_client_cls.return_value = mock_instance
        mock_instance.client.bind_tools.return_value.invoke.side_effect = Exception("LLM Failure")

        agent = CodingAgent()
        state = State(task="Fail", code="", docs="", checklist=[], messages=[], error="")
        result = agent.generate_code(state)
        assert "error" in result

    @patch("backend.agents.coding_agent.CodingAgent._execute_tool_call")
    @patch("backend.agents.coding_agent.LLMClient")
    def test_coding_agent_with_tool_call(self, mock_llm_client_cls, mock_exec):
        mock_instance = MagicMock()
        mock_llm_client_cls.return_value = mock_instance

        mock_resp_1 = MagicMock()
        mock_resp_1.tool_calls = [{"name": "create_code_file", "args": {"filename": "test.py", "content": "pass"}, "id": "1"}]
        mock_resp_2 = MagicMock()
        mock_resp_2.tool_calls = []
        mock_resp_2.content = "Done"

        mock_instance.client.bind_tools.return_value.invoke.side_effect = [mock_resp_1, mock_resp_2]
        mock_exec.return_value = MagicMock()

        agent = CodingAgent()
        state = State(task="Create file", code="", docs="", checklist=[], messages=[], error="")
        result = agent.generate_code(state)
        assert result["code"] == "Done"
