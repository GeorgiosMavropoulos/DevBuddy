from backend.state.state import State
import os
from backend.llm.llm_client import LLMClient
from typing import Dict
class TestWriter:
    def __init__(self):
          model = os.getenv('MODEL')
          api_key = os.getenv('GEMINI_API_KEY')
          temp = 0.5
          self.llm = LLMClient(model,temp,api_key)

    def write_tests(self, state: State) -> Dict:
        response = self.llm.client.invoke(input=f"Write unit tests for:\n{state['code']}")
        return {"docs": state.get("docs", []) + [f"\n\nTESTS:\n{response.content}"]}