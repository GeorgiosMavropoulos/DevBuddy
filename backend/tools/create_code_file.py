"""This module contains the tools to allow the llm to create a code file and write inside code"""
from langchain_core.tools import tool
import os
class CodeTool:
    def __init__(self):
        pass

    @tool
    @staticmethod
    def create_code_file(filename: str, code: str)->str:
       
        """Creates a new file or overwrites an existing file with the provided code.
        
        Args:
            filename: The file path and name (e.g., 'main.py' or 'src/utils.py').
            code: The complete, runnable source code to write into the file.
        """

        if filename is None:
            return'Please provide filename'

        #create a subdirectory if needs be
        directory = os.path.dirname(filename)
        if directory:
            os.makedirs(directory, exist_ok=True)

        
        try:
            with open(filename, 'w',encoding='utf-8') as file:
                file.write(code)

            return f"Success: Code written to '{filename}'."
        except IOError as e:
            return f'Error, cannot write the code: {e}'
            
    