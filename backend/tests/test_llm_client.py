import pytest
from backend.llm.llm_client import LLMClient

def test_validate_init_args_model():
    # Invalid model type
    with pytest.raises(TypeError, match="Model must be a valid string"):
        LLMClient._validate_init_args(None, 0.5, "key")
    with pytest.raises(TypeError, match="Model must be a valid string"):
        LLMClient._validate_init_args(123, 0.5, "key")

    # Empty model string
    with pytest.raises(ValueError, match="Model cannot contain whitespaces"):
        LLMClient._validate_init_args("   ", 0.5, "key")

def test_validate_init_args_temp():
    # Invalid temp type
    with pytest.raises(TypeError, match="Temp must be a valid int/float"):
        LLMClient._validate_init_args("gemini-pro", True, "key")
    with pytest.raises(TypeError, match="Temp must be a valid int/float"):
        LLMClient._validate_init_args("gemini-pro", "0.5", "key")

    # Invalid temp value (negative or non-finite)
    with pytest.raises(ValueError, match="Temp must be a valid positive finite number"):
        LLMClient._validate_init_args("gemini-pro", -0.1, "key")
    with pytest.raises(ValueError, match="Temp must be a valid positive finite number"):
        LLMClient._validate_init_args("gemini-pro", float('inf'), "key")

def test_validate_init_args_apikey():
    # Invalid api_key type
    with pytest.raises(TypeError, match="api_key must be a valid string"):
        LLMClient._validate_init_args("gemini-pro", 0.5, None)
    with pytest.raises(TypeError, match="api_key must be a valid string"):
        LLMClient._validate_init_args("gemini-pro", 0.5, 123)

    # Empty api_key string
    with pytest.raises(ValueError, match="api_key cannot contain whitespaces"):
        LLMClient._validate_init_args("gemini-pro", 0.5, "   ")
