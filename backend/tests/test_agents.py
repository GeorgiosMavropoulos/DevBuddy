import pytest
from unittest.mock import MagicMock, patch
from backend.agents.coding_agent import CodingAgent
from backend.agents.documentation_write import DocumentationWriter
from backend.agents.test_writer import TestWriter
from backend.state.state import State

@patch("backend.agents.coding_agent.LLMClient")
def test_coding_agent(mock_llm_client_cls):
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

@patch("backend.agents.documentation_write.LLMClient")
def test_documentation_writer(mock_llm_client_cls):
    mock_llm_instance = MagicMock()
    mock_llm_client_cls.return_value = mock_llm_instance

    mock_response = MagicMock()
    mock_response.content = "This is documentation for the code."
    mock_llm_instance.client.invoke.return_value = mock_response

    writer = DocumentationWriter()
    state: State = {
        "task": "Document code",
        "code": "x = 1",
        "docs": "",
        "checklist": [],
        "messages": [],
        "error": ""
    }

    result = writer.write_documentation(state)
    assert result["docs"] == "This is documentation for the code."

@patch("backend.agents.test_writer.LLMClient")
def test_test_writer(mock_llm_client_cls):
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
<<<<<<< HEAD
    assert "messages" in result
=======
    assert "messages" in result
>>>>>>> main
