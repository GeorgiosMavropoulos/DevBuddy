"""
Test suite for the Embeddings class in backend.ingestion.embeddings.

This module validates batch size configuration, chunk processing,
and mock interaction with the Gemini API for successful embedding generation.
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from unittest.mock import MagicMock, patch
from ingestion.embeddings import Embeddings


def test_embeddings_initialization():
    """
    Test that the Embeddings class initializes successfully with default
    and custom batch sizes.
    """
    embeddings = Embeddings(batch_size=50)
    assert embeddings.batch_size == 50


@patch("ingestion.embeddings.genai.Client")
def test_create_embeddings_success(mock_genai_client):
    """
    Test that create_embeddings successfully processes text chunks
    and returns expected embedding vectors using the Gemini client.
    """
    mock_client_instance = MagicMock()
    mock_genai_client.return_value = mock_client_instance

    mock_embedding_obj = MagicMock()
    mock_embedding_obj.values = [0.1, 0.2, 0.3]
    mock_response = MagicMock()
    mock_response.embeddings = [mock_embedding_obj]
    mock_client_instance.models.embed_content.return_value = mock_response

    chunk = "a" * 1000
    embeddings_instance = Embeddings(batch_size=100)
    result = embeddings_instance.create_embeddings([chunk])

    mock_client_instance.models.embed_content.assert_called_once()
    assert result == [[0.1, 0.2, 0.3]]
