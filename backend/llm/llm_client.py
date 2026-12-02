"""This Module instanciates the reusable LLM client"""
from langchain_google_genai import ChatGoogleGenerativeAI
import math
import os
from dotenv import load_dotenv
load_dotenv()
class LLMClient:
    def __init__(self,model:str,temp:float,api_key:str):

        #validate against constructor inputs
        LLMClient._validate_init_args(model,temp,api_key)

        if not api_key or not model:
            raise ValueError("Missing GEMINI_API_KEY or MODEL in .env file")
        self.model = model
        self.temp = temp
        self.api_key = api_key


        #instanciate the client
        self.client = ChatGoogleGenerativeAI(
                model = self.model,
                temperature=self.temp,
                google_api_key = self.api_key
            )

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


    def chat_with_llm(self,question:str)->str:
         """Chat with llm"""

         #raise an error if question is none, not a string
         if not isinstance(question,str) or not question.strip() or question is None:
              raise ValueError('Please provide a valid question. (no white spaces)')

         #get response
         response = self.client.invoke(question)

         return response.text


apikey = os.getenv("GEMINI_API_KEY")
model = os.getenv("MODEL")
llm = LLMClient(model,temp=0.5,api_key=apikey)

question = 'Hey, tell me what date do we have today'
answer = llm.chat_with_llm(question=question)
print(answer)




    

    