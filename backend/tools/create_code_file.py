"""This module contains tools that allow the LLM to create and write code files, as well as read existing files.

These methods are utilized by agents such as the coding agent and the test writer to read source code
and write concrete implementation files or unit tests.
"""

import os
from pathlib import Path
from langchain_core.tools import tool

class CodeTool:
    """A collection of tools for file creation and reading operations used by agents."""
    
    def __init__(self):
        pass

   
    @staticmethod
    @tool
    def create_code_file(filename: str, code: str) -> str:
        """Creates a new file  file with the provided code.

        Args:
            filename: The file path and name (e.g., 'main.py' or 'src/utils.py').
            code: The complete, runnable source code to write into the file.

        Returns:
            A success message or an error string if validation or writing fails.
        """
        if not filename or not isinstance(filename, str) or not filename.strip():
            return "Error: Please provide a valid, non-empty filename string."
        
        if code is None or not isinstance(code, str):
            return "Error: Code content must be a valid string."

        # Create subdirectories if necessary
        directory = os.path.dirname(filename)
        if directory:
            try:
                os.makedirs(directory, exist_ok=True)
            except OSError as e:
                return f"Error: Cannot create directory '{directory}': {e}"

        try:
            with open(filename, 'a', encoding='utf-8') as file:
                file.write(code)
            return f"Success: Code written to '{filename}'."
        except IOError as e:
            return f"Error, cannot write the code: {e}"

    
    @staticmethod
    @tool
    def display_covered_testing(test_cases: list[str]) -> str:
        """Format all covered test cases into a numbered list.

        Args:
            test_cases: A list of test case descriptions covered by the test suite.

        Returns:
            A numbered string listing all covered test cases, or an error message.
        """
        if not isinstance(test_cases, list) or not test_cases:
            return "Error: test_cases must be a non-empty list of strings."

        cleaned = []
        for i, tc in enumerate(test_cases, start=1):
            if not isinstance(tc, str) or not tc.strip():
                return f"Error: Test case at position {i} must be a non-empty string."
            cleaned.append(f"{i}. {tc.strip()}")

        return "\n".join(cleaned)




    
    @staticmethod
    @tool
    def read_file(filename: str) -> str:
        """Reads a file based on the given filename. Validates whether the file exists or not.

        Args:
            filename: The file path to read (str).

        Returns:
            The contents of the file as a string, or an error message if validation or reading fails.
        """
        if not filename or not isinstance(filename, str) or not filename.strip():
            return "Error: Please provide a valid, non-empty filename string."

        path_obj = Path(filename)
        if not path_obj.is_file():
            return f"Error: File not found or is not a valid file: '{filename}'"

        try:
            with open(filename, 'r', encoding='utf-8') as file:
                content = file.read()
            return content
        except IOError as e:
            return f"Error, cannot read the file: {e}"
