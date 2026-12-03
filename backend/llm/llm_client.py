"""This Module instanciates the reusable LLM client"""
from langchain_google_genai import ChatGoogleGenerativeAI
import math
import os
from backend.tools.create_code_file import CodeTool
from google.genai import errors
from backend.prompts.code_prompt.code_prompt import CodePrompt
from backend.api_errors.gemini_errors import GEMINI_ERROR_MAP
from dotenv import load_dotenv
from langchain.agents import create_agent
load_dotenv()
code_tools = CodeTool()
class LLMClient:
    def __init__(self,model:str,temp:float,api_key:str):

        #validate against constructor inputs
        LLMClient._validate_init_args(model,temp,api_key)

        if not api_key or not model:
            raise ValueError("Missing api key or model in .env file")
        self.model = model
        self.temp = temp
        self.api_key = api_key
        self.code_prompt = CodePrompt()
        self.tools = [code_tools.create_code_file]
        
        #instanciate the client
        self.client = ChatGoogleGenerativeAI(
                model = self.model,
                temperature=self.temp,
               
                google_api_key = self.api_key
            )

        
                    #create react agent
         # Create the agent with tools, dynamic system_prompt
        self.agent_coding = create_agent(
            model=self.client,
            tools=self.tools,
            system_prompt=self.code_prompt.get_coding_prompt(available_tools=self.tools)
            
        )

        #fallback per HTTP code if status tring differs (e.g. "too many requests")
        self. HTTP_DEFAULT_MAP: dict[int, dict] = {
            code: info for (code, _), info in GEMINI_ERROR_MAP.items()
        }

    @staticmethod
    def _validate_init_args(model:str,temp:float,api_key:str)->None:
        """
           Validate against falsed inputs for constructor

           Args:
               model:str -> LLM model
               temp:float -> reasoning temperature
               api_key:str -> LLMs provider api_key

           Returns: None

           Raises:
                  TypeError:
                            Model is not a valid string (no whitespaces)
                            api_key is not string (no whitespaces)
                            temp is not a valid int/float
                  ValueError:
                            Model is None
                            temp is not a valid finite number or is bool, none
                            api_key is has not a valid value
                            
                            
        """

        if not isinstance(model,str) or model is None:
            raise TypeError('Model must be a valid string and not None')
        elif not model.strip():
            raise ValueError('Model cannot contain whitespaces')

        if isinstance(temp, bool) or not isinstance(temp, (int, float)):
   
            raise TypeError('Temp must be a valid int/float and not None')
        elif not math.isfinite(temp) or temp < 0:
            raise ValueError('Temp must be a valid positive finite number')


        if not isinstance(api_key,str) or api_key is None:
                    raise TypeError('api_key must be a valid string and not None')
        elif not api_key.strip():
            raise ValueError('api_key cannot contain whitespaces')

  
    def get_error_info(self,err: errors.APIError) -> dict:
        """Returns GEMINI API error metadata"""
        status = err.status or ""
        return (
            GEMINI_ERROR_MAP.get((err.code, status))
            or self.HTTP_DEFAULT_MAP.get(err.code)
            or {
                "retryable": False,
                "cause": f"Unhandled API error ({err.code} - {status}).",
                "action": "Inspect error message and logs.",
            }
        )


    def code_execution(self, user_input: str) -> str:
        """Function to call the coding agent"""
        if user_input is None:
             raise ValueError('Please provide user input')
        result = self.agent_coding.invoke({
            "messages": [{"role": "user", "content": user_input}]
        })
        return result["messages"][-1].content #return the last message

    
    
    def chat_with_llm(self,question:str)->str:
         """Chat with llm"""

         #raise an error if question is none, not a string
         if not isinstance(question,str) or not question.strip() or question is None:
              raise ValueError('Please provide a valid question. (no white spaces)')
         try:
            #get response
            response = self.client.invoke(question)


            #validate whether there is a tool call
            if getattr(response, "tool_calls", None):
                #get tool call
                tool_call = response.tool_calls[0]
                tool_name = tool_call["name"] #get tool call name

                #if tool name is create_code_file execute the function
                if tool_name == "create_code_file":
                    return self.code_execution(question)
            #raise an error if empty response occurs
            if not response.text:
                reason = (
                    response.candidates[0].finish_reason
                    if response.candidates
                    else "UNKNOWN"
                )
                raise ValueError(f"Empty response. Finish reason: {reason}")
            
            return response.text
            
         except errors.APIError as e:

              #call get_error_info function to diagnose failures
              info = self.get_error_info(e)

              #print the final error
              print(
                f"[Gemini Fatal Error] HTTP {e.code} ({e.status})\n"
                f"  Cause : {info['cause']}\n"
                f"  Action: {info['action']}\n"
                f"  Detail: {e.message}"
            )
              raise
              




