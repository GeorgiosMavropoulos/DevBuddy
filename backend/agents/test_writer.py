import pytest
from backend.state.state import State
import os
from backend.llm.llm_client import LLMClient
from typing import Dict
from backend.api_errors.gemini_errors import GeminiErrors
from backend.tools.create_code_file import CodeTool
from backend.tools.checklist_tools import ChecklistTool
from backend.tools.checklist_tools import ChecklistTool
from backend.state.state import State
from backend.prompts.test_code_prompt.tester_prompt import TestPrompt
from langchain_core.messages import ToolMessage
from langchain_core.messages import AnyMessage, HumanMessage, SystemMessage, ToolMessage
from typing import List
class TestWriter:
    __test__ = False
    def __init__(self):
          model = os.getenv('MODEL')
          api_key = os.getenv('GEMINI_API_KEY')
          temp = 0.5
          self.llm = LLMClient(model,temp,api_key)
          self.testing_tool = CodeTool()
          self.check_list_tool = ChecklistTool()
          

          self.tools = [
                      self.testing_tool.create_code_file,
                      self.testing_tool.read_file,
                      self.testing_tool.display_covered_testing,
                      ChecklistTool.add_step,
                      ChecklistTool.complete_step,
                  ]

          #bind the tool
          self.llm_with_tools = self.llm.client.bind_tools(self.tools)
          self.gemini_errors = GeminiErrors()
          self.test_prompt = TestPrompt()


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

                #read file invokation
                elif tool_name == "read_file":
                     try:
                          tool_result = CodeTool.read_file.invoke(tool_args)
                     except Exception as e:
                                             tool_result = f"Error: {e}"

                elif tool_name == "display_covered_testing":
                       try:
                              tool_result = CodeTool.display_covered_testing(tool_args)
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

    def write_tests(self, state: State) -> Dict:
        """
        
           Reads a given coding file to get the context.
           It calls read_file(filename) to execute this task.
           Then it creates a new file and writes code to test it using generate_code_file(filename).
           After completing its task, it returns a check list with its accomplishments.
           Args:
                           state: State from State graph which contains task,code docs. This agent only returns the code to the task output.
                      
                      Returns: 
                               Dictionary: [state,written test]
        """
        #create a dynamic string with available tools
        tool_names = ", ".join([t.name for t in self.tools])
        checklist = [dict(item) for item in state.get("checklist", [])] #use checklist from State
        #get code files
        code_files =  state.get("generated_files", [])

        #contains the prompt for the coding agent and the format_checklist method to produce a checklist
        system_text = (
                    f"{self.test_prompt.get_testing_prompt( available_tools=tool_names,code_files=code_files,)}\n\n"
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