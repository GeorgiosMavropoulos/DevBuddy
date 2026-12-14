import os

from backend.llm.llm_client import LLMClient

from backend.api_errors.gemini_errors import GeminiErrors
from backend.tools.create_code_file import CodeTool
from backend.tools.checklist_tools import ChecklistTool
from backend.state.state import State
from langchain_core.messages import ToolMessage
from backend.prompts.code_prompt.code_prompt import CodePrompt


from typing import Dict, List
from langchain_core.messages import AnyMessage, HumanMessage, SystemMessage, ToolMessage
class CodingAgent:
    def __init__(self):
        model = os.getenv('MODEL')
        api_key = os.getenv('GEMINI_API_KEY')
        temp = 0.5
        self.llm = LLMClient(model,temp,api_key)
        self.check_list_tool = ChecklistTool()
        #define objects to access the tools
        self.code_prompt = CodePrompt()
        self.code_tool = CodeTool()
        
        self.tools = [
            self.code_tool.create_code_file,
            ChecklistTool.add_step,
            ChecklistTool.complete_step,
        ]
        #bind the tool
        self.llm_with_tools = self.llm.client.bind_tools(self.tools)
        self.gemini_errors = GeminiErrors()


    def _execute_tool_call(self, tool_call: Dict, generated_files: list[Dict],checklist: List[Dict],) -> ToolMessage:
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
        try:
            #create code file invokation
            if tool_name == "create_code_file":
                try:
                    tool_result = CodeTool.create_code_file.invoke(tool_args)
                    generated_files.append(tool_args)
                except Exception as e:
                    tool_result = f"Error: {e}"

            #create add_step to checklist invokation
            elif tool_name == 'add_step':
                cleaned_step = ChecklistTool.add_step.invoke(tool_args)
                checklist.append({"step": cleaned_step, "done": False})
                tool_result = f"Added step {len(checklist)}: {cleaned_step}"

            #create completed_step for checklist invokation
            elif tool_name == "complete_step":
                    
                    tool_result = ChecklistTool.complete_step.invoke(tool_args)
                    idx = tool_args["index"] - 1
                    if 0 <= idx < len(checklist):
                        checklist[idx]["done"] = True
                    else:
                        tool_result = f"Error: invalid step index {tool_args['index']}" 
                
            else:
                tool_result = f"Error: unknown tool {tool_name}"

            
        except Exception as e:
           tool_result = f"Error: {e}" #return an gemini error during tool call
        print(f"[tool] {tool_name}({tool_args}) -> {tool_result}")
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
        checklist = [dict(item) for item in state.get("checklist", [])] #use checklist from State

        #contains the prompt for the coding agent and the format_checklist method to produce a checklist
        system_text = (
            f"{self.code_prompt.get_coding_prompt(available_tools=tool_names)}\n\n"
            f"Current checklist:\n{self.check_list_tool.format_checklist(checklist)}"
        )

        #this contains the state from the graph to forward it to the other agents
        task_msg = HumanMessage(content=state["task"])
        #define an empty list called new_messages in order not to delete the previous one and join new + old messages.
        new_messages: List[AnyMessage] = [task_msg]
        generated_files: List[Dict] = []

        #create the messages with prompt and human's task
        messages: List[AnyMessage] = [
        SystemMessage(content=system_text),
        *state.get("messages", []),
        task_msg,
    ]             
        
        

        try:
            ##validate whether a tool was requested
                    for _ in range(20): 
                         response =  self.llm_with_tools.invoke(messages) #new call on each round
                         messages.append(response)  
                         #append the new messages
                         new_messages.append(response)
            
                         #this means bot's task ended and returns the response
                         if not response.tool_calls:
                             return {
                            "code": response.content,
                            "generated_files": [f["filename"] for f in generated_files],
                            "checklist": checklist,
                            "messages": new_messages,
                        }
                                    
                         
                         #if tool call was requested
                         for tool_call in response.tool_calls:
                            #if bot requested to call create_code_file
                             tool_message = self._execute_tool_call(tool_call, generated_files, checklist)
                                       
                             #append the tool message response in message's list
                             messages.append(tool_message)   
                             new_messages.append(tool_message)   

                    #if the model fails to finish in a 20 round loop return the following state
                    return {
                            "code": "",
                            "checklist": checklist,
                            "messages": new_messages,
                            "error": "Max tool iterations reached",
                        }    
                            

                    
        except Exception as e:
            return {
            "code": "",
            "checklist": checklist,
            "messages": new_messages,
            "error": self.gemini_errors.format_gemini_error(e),
        }







