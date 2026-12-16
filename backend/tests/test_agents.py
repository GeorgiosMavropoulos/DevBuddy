"""Unit tests for the coding, documentation, and test-writing agents.

Coding and test-writing agents consume streamed async LLM responses, so their
tests mock ``astream`` with an async generator and execute the agent coroutine
through ``asyncio.run``.
"""

import asyncio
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

    # Async generator emulating astream yielding a single response chunk.
    async def fake_astream(*args, **kwargs):
        yield mock_response

    mock_llm_instance.client.bind_tools.return_value.astream = fake_astream

    agent = CodingAgent()
    state: State = {
        "task": "Write a hello world script",
        "code": "",
        "docs": "",
        "checklist": [],
        "messages": [],
        "error": ""
    }

    # The agent method is now async, so run it to completion on an event loop.
    result = asyncio.run(agent.generate_code(state))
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

    # Async generator emulating astream yielding a single response chunk.
    async def fake_astream(*args, **kwargs):
        yield mock_response

    mock_llm_instance.client.bind_tools.return_value.astream = fake_astream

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

    # The agent method is now async, so run it to completion on an event loop.
    result = asyncio.run(writer.write_tests(state))
    assert "def test_foo()" in result["code"]

    assert "messages" in result
    assert "messages" in result
