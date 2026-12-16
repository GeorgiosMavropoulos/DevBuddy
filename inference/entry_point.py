"""This is the main entry point of the CLI"""
import asyncio
import uuid

from workflow.workflow import Workflow
from backend.tools.checklist_tools import ChecklistTool


async def main() -> None:
    """Run the interactive CLI loop and stream async workflow results."""
    workflow = Workflow()

    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    is_first_turn = True
    while True:
        task = input(" Enter software task or press /bye to exit: ")
        if task.lower() == '/bye':
            break

        print("\nChoose an agent:")
        print("1. Code Generator - writes Python code for your task")
        print("2. Documentation Writer -explains the code")
        print("3. Test Writer - creates tests for the code")
        print("4. Full Pipeline - does all of the above\n")

        agent_choice = input("Select option (1-4): ").strip()
        while agent_choice not in {"1", "2", "3", "4"}:
            agent_choice = input("Please choose between 1-4: ").strip()

        state = {"task": task}
        if is_first_turn:
            state["code"] = ""
            state["docs"] = ""
            state["checklist"] = []
            is_first_turn = False

        graph = workflow.execute_workflow(agent_choice)
        out = {}
        async for update in graph.astream(state, config=config, stream_mode="values"):
            out = update

        if out.get("error"):
            print(f"\nError: {out['error']}")

        print("\nChecklist:")
        print(ChecklistTool.format_checklist(out.get("checklist", [])))


if __name__ == "__main__":
    asyncio.run(main())

