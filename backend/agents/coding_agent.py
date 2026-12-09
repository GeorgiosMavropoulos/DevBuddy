import os
from langchain_core.messages import SystemMessage, HumanMessage
from backend.llm.llm_client import LLMClient
from typing import  Dict
from backend.tools.create_code_file import CodeTool
from backend.state.state import State
from backend.prompts.code_prompt.code_prompt import CodePrompt
from google.api_core.exceptions import GoogleAPIError, ResourceExhausted, ServiceUnavailable
class CodingAgent:
    def __init__(self):
        model = os.getenv('MODEL')
        api_key = os.getenv('GEMINI_API_KEY')
        temp = 0.5
        self.llm = LLMClient(model,temp,api_key)

        self.tools = [CodeTool.create_code_file]

        self.code_prompt = CodePrompt()

        #bind the tool
        self.llm_with_tools = self.llm.client.bind_tools(self.tools)

    def generate_code(self, state: State) -> Dict:

        #create a dynamic string with available tools
        tool_names = ", ".join([t.name for t in self.tools])

        #create the messages with prompt and human's task
        messages = [SystemMessage(content=self.code_prompt.get_coding_prompt(available_tools=tool_names)),
            HumanMessage(content=state['task'])]

        try:
         response = self.llm_with_tools.invoke(messages)
         response = self.llm_with_tools.invoke(messages)
         

        
        except ResourceExhausted:
            # 429 Too Many Requests / Quota exceeded
            return {"code": "Error: Rate limit."}
        except (ServiceUnavailable, GoogleAPIError) as e:
            #network problem or wrong api key
            return {f"code":"Error: wrong api key or network error: {e}"}
        except Exception as e:
            return {f"code":"Error: {e}"}

        generated_code = ""
        ##validate whether a tool was requested
        if response.tool_calls:
                        for tool_call in response.tool_calls:
                            if tool_call["name"] == "create_code_file":
                                args = tool_call["args"]
                                generated_code = args.get("code", "")

                                #execute the tool
                                tool_result = CodeTool.create_code_file.invoke(args)
                                print(tool_result)
        else:
                generated_code = str(response.content)
        
        return {"code": generated_code}






