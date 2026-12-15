import pytest
from workflow.workflow import Workflow

@pytest.mark.parametrize("agent_choice", ["1", "2", "3", "4"])
def test_workflow_execute(agent_choice):
    wf = Workflow()
    compiled_graph = wf.execute_workflow(agent_choice)
    assert compiled_graph is not None
