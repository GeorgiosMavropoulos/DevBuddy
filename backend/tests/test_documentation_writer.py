import pytest
from unittest.mock import MagicMock, patch
from backend.agents.documentation_write import DocumentationWriter
from backend.state.state import State

class TestDocumentationWriter:
    @patch("backend.agents.documentation_write.LLMClient")
    def test_documentation_writer(self, mock_llm_client_cls):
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

    @patch("backend.agents.documentation_write.LLMClient")
    def test_documentation_writer_edge_cases(self, mock_llm_client_cls):
        mock_instance = MagicMock()
        mock_llm_client_cls.return_value = mock_instance
        mock_resp = MagicMock()
        mock_resp.content = "Doc content"
        mock_instance.client.invoke.return_value = mock_resp

        writer = DocumentationWriter()
        state = State(task="Doc", code="x = 1", docs="", checklist=[], messages=[], error="")
        res = writer.write_documentation(state)
        assert res["docs"] == "Doc content"

        mock_instance.client.invoke.side_effect = Exception("Doc error")
        with pytest.raises(Exception):
            writer.write_documentation(state)
