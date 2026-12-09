import os

from backend.llm.llm_client import LLMClient
from typing import  Dict
from backend.state.state import State


class CodingAgent:
    def __init__(self):
        model = os.getenv('MODEL')
        api_key = os.getenv('GEMINI_API_KEY')
        temp = 0.5
        self.llm = LLMClient(model,temp,api_key)

    def generate_code(self, state: State) -> Dict:
        
        response = self.llm.client.invoke(input=f"Write clean Python code for: {state['task']}")
        return {"code": response.content}






