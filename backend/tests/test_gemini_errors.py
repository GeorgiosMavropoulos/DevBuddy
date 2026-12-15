import pytest
from backend.api_errors.gemini_errors import GeminiErrors

def test_gemini_errors_formatting():
    ge = GeminiErrors()

    # Test exact (code, status) match
    class MockError(Exception):
        def __init__(self, message, code=429, status="RESOURCE_EXHAUSTED"):
            super().__init__(message)
            self.code = code
            self.status = status

    err = MockError("Rate limit exceeded")
    result = ge.format_gemini_error(err)
    assert "[429 RESOURCE_EXHAUSTED]" in result
    assert "retryable=True" in result

    # Test code extracted via regex from message
    class MockErrorRegex(Exception):
        def __init__(self, message):
            super().__init__(message)

    err_regex = MockErrorRegex("Error 500 internal server error")
    result_regex = ge.format_gemini_error(err_regex)
    assert "[500" in result_regex

    # Test unknown error fallback
    err_unknown = Exception("Something totally random happened")
    result_unknown = ge.format_gemini_error(err_unknown)
    assert "Unexpected error: Something totally random happened" in result_unknown
