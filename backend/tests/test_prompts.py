import pytest
from backend.prompts.code_prompt.code_prompt import CodePrompt
from backend.prompts.test_code_prompt.tester_prompt import TestPrompt

def test_code_prompt():
    cp = CodePrompt()
    prompt = cp.get_coding_prompt(available_tools="create_code_file")
    assert "You are a coding agent" in prompt
    assert "create_code_file" in prompt

def test_test_prompt():
    tp = TestPrompt()
    prompt = tp.get_testing_prompt(code_files=["main.py"], available_tools="read_file")
    assert "You are a coding test agent" in prompt
    assert "main.py" in prompt
    assert "read_file" in prompt
