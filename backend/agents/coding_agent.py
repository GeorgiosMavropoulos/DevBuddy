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

        self.code_prompt = CodePrompt()
        self.code_tool = CodeTool()
        self.tools =[self.code_tool.create_code_file]
        #bind the tool
        self.llm_with_tools = self.llm.client.bind_tools(self.tools)


    def _execute_tool_call(self, tool_call: Dict, generated_files: list[Dict]) -> ToolMessage:
        """
           Executes a tool call when it's called. Contains the if/else logic between tools and throws
           an exeception ofr an unknown tool or a general one if tool fails to execute

           Args:
                   tool_call: Call to a specific tool (dict[str,str])
                   generated_files: The code files the model generated list(dict[str,str])

            Returns:
                    A ToolMessage type hint so the system can read tool's json.
        """
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]

        if tool_name == "create_code_file":
            try:
                tool_result = CodeTool.create_code_file.invoke(tool_args)
                generated_files.append(tool_args)
            except Exception as e:
                tool_result = f"Error: {e}"
        else:
            tool_result = f"Error: unknown tool {tool_name}"

        return ToolMessage(content=str(tool_result), tool_call_id=tool_call["id"])

    def generate_code(self, state: State) -> Dict:
        """Calls the coder to generate code files. Uses the State accepts user's prompt + system's prompt and returns LLM's response.
           Calls _execute_tool_call to execute tool call if any. 
           Args:
                state: State from State graph which contains task,code docs. This agent only returns the code to the task output.
           
           Returns: 
                    Dictionary: [state,written code]
        """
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
            
                         #this means bot's task ended and returns the response
                         if not response.tool_calls:
                             return {"code":response.content}
                            
                         
                         #if tool call was requested
                         for tool_call in response.tool_calls:
                            #if bot requested to call create_code_file
                             tool_message = self._execute_tool_call(tool_call, generated_files)
                                       
                         #append the tool message response in message's list
                         messages.append(tool_message)          
                  

        
        except ResourceExhausted as e:
            # 429 Too Many Requests / Quota exceeded
            return {"code": "Error: Rate limit:{e}."}
        except (ServiceUnavailable, GoogleAPIError) as e:
            #network problem or wrong api key
            return {f"code":"Error: wrong api key or network error: {e}"}
        except Exception as e:
            return {f"code":"Error: {e}"}

        
        parts = [f"# === {name} ===\n{code}" for name, code in generated_files]
        if error:
            parts.append(error)

        return {"code": "\n\n".join(parts) or final_text}






