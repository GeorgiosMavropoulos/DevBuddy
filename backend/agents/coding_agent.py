import os
from langchain_core.messages import SystemMessage, HumanMessage
from backend.llm.llm_client import LLMClient
from typing import  Dict
from backend.tools.create_code_file import CodeTool
from backend.state.state import State
from langchain_core.messages import ToolMessage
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

        
        generated_files = []
        final_text = ""
        error = None

        try:
            ##validate whether a tool was requested
                    for _ in range(20): 
                         response =  self.llm_with_tools.invoke(messages) #new call on each round
                         messages.append(response)  
            
                         #this means bot's task ended
                         if not response.tool_calls:
                             print(response.content)
                             break
                         for tool_call in response.tool_calls:
                            if tool_call["name"] == "create_code_file":
                                try:
                                    tool_result = CodeTool.create_code_file.invoke(tool_call["args"])
                                    generated_files.append(tool_call["args"])
                                except Exception as e:
                                    tool_result = f"Error: {e}"
                            else:
                                tool_result = f"Error: unknown tool {tool_call['name']}"
            
                            print(tool_result)
            
                            messages.append(
                        ToolMessage(content=str(tool_result), tool_call_id=tool_call["id"])
                    )
            
                    else:
                            generated_code = str(response.content)                   
               

        
        except ResourceExhausted:
            # 429 Too Many Requests / Quota exceeded
            return {"code": "Error: Rate limit."}
        except (ServiceUnavailable, GoogleAPIError) as e:
            #network problem or wrong api key
            return {f"code":"Error: wrong api key or network error: {e}"}
        except Exception as e:
            return {f"code":"Error: {e}"}

        
        parts = [f"# === {name} ===\n{code}" for name, code in generated_files]
        if error:
            parts.append(error)

        return {"code": "\n\n".join(parts) or final_text}






