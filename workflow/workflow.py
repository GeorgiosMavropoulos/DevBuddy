"""This module contains the workflow class with the main workflow function"""
from langgraph.graph import StateGraph
from backend.agents.coding_agent import CodingAgent, State
from langgraph.checkpoint.memory import InMemorySaver
from backend.agents.documentation_write import DocumentationWriter
from backend.agents.test_writer import TestWriter

class Workflow:

   def __init__(self):
      #create the checkpoint
      self.checkpoint= InMemorySaver()

   def execute_workflow(self,agent_name: str):
    """
       Executes the requested workflow. Accepts the chosen agent, initializes the StateGraph and execute the
       workflow.
       Args:
            agent_name: chosen agent from the menu (str)
    """
    

    g = StateGraph(State)
    code_agent, doc_agent, test_agent = CodingAgent(), DocumentationWriter(), TestWriter()

    if agent_name == "1":  
        g.add_node("generate_code", code_agent.generate_code)
        g.set_entry_point("generate_code")

    elif agent_name == "2": 
        g.add_node("write_documentation", doc_agent.write_documentation)
        g.set_entry_point("write_documentation")

    elif agent_name == "3": 
        g.add_node("write_tests", test_agent.write_tests)
        g.set_entry_point("write_tests")

    elif agent_name == "4": 
        g.add_node("generate_code", code_agent.generate_code)
        g.add_node("write_documentation", doc_agent.write_documentation)
        g.add_node("write_tests", test_agent.write_tests)
        g.set_entry_point("generate_code")
        g.add_edge("generate_code", "write_documentation")
        g.add_edge("write_documentation", "write_tests")

    return g.compile(checkpointer=self.checkpoint)
  