import os
from langgraph.graph import StateGraph
from backend.llm.llm_client import LLMClient
from typing import TypedDict, Dict
class State(TypedDict):
    task: str
    code: str
    docs: str

class CodingAgent:
    def __init__(self):
        model = os.getenv('MODEL')
        api_key = os.getenv('GEMINI_API_KEY')
        temp = 0.5
        self.llm = LLMClient(model,temp,api_key)

    def generate_code(self, state: State) -> Dict:
        
        response = self.llm.client.invoke(input=f"Write clean Python code for: {state['task']}")
        return {"code": response.content}

class DocumentationWriter:
    def __init__(self):
      model = os.getenv('MODEL')
      api_key = os.getenv('GEMINI_API_KEY')
      temp = 0.5
      self.llm = LLMClient(model,temp,api_key)


    def write_documentation(self, state: State) -> Dict:
        response = self.llm.client.invoke(input=f"Write concise documentation for:\n{state['code']}")
        return {"docs": response.content}


class TestWriter:
    def __init__(self):
          model = os.getenv('MODEL')
          api_key = os.getenv('GEMINI_API_KEY')
          temp = 0.5
          self.llm = LLMClient(model,temp,api_key)

    def write_tests(self, state: State) -> Dict:
        response = self.llm.client.invoke(input=f"Write unit tests for:\n{state['code']}")
        return {"docs": state.get("docs", "") + "\n\nTESTS:\n" + response.content}


