"""This is the main entry point of the CLI"""
from workflow.workflow import Workflow
workflow = Workflow()

while True:
    task = input(" Enter software task or press /bye to exit: ")
    if task.lower() == '/bye':
        break

    print("\nChoose an agent:")
    print("1. Code Generator - writes Python code for your task")
    print("2. Documentation Writer -explains the code")
    print("3. Test Writer - creates tests for the code")
    print("4. Full Pipeline - does all of the above\n")
    
    agent_choice = input("Select option (1-4): ")
    


    state = {"task": task, "code": "", "docs": ""}
    out = workflow.execute_workflow(agent_choice).invoke(state)

    print("\n=== CODE ===\n", out.get("code", ""))
    print("\n=== DOCUMENTATION & TESTS ===\n", out.get("docs", ""))
