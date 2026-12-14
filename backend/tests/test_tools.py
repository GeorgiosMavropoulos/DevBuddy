import pytest
from backend.tools.checklist_tools import ChecklistTool
from backend.tools.create_code_file import CodeTool

def test_checklist_tool():
    # add_step
    step = ChecklistTool.add_step.invoke({"step": "  Write tests  "})
    assert step == "Write tests"

    with pytest.raises(Exception):
        ChecklistTool.add_step.invoke({"step": 123})

    # complete_step
    res = ChecklistTool.complete_step.invoke({"index": 1})
    assert res == "Completed step 1"

    with pytest.raises(Exception):
        ChecklistTool.complete_step.invoke({"index": 0})

    # format_checklist (static method, not a langchain tool)
    assert ChecklistTool.format_checklist([]) == "No steps yet."

    checklist = [{"step": "Step A", "done": True}, {"step": "Step B", "done": False}]
    formatted = ChecklistTool.format_checklist(checklist)
    assert "1. [x] Step A" in formatted
    assert "2. [ ] Step B" in formatted

    with pytest.raises(ValueError):
        ChecklistTool.format_checklist("not a list")
    with pytest.raises(ValueError):
        ChecklistTool.format_checklist(["not a dict"])
    with pytest.raises(ValueError):
        ChecklistTool.format_checklist([{"done": False}])
    with pytest.raises(ValueError):
        ChecklistTool.format_checklist([{"step": "A", "done": "not bool"}])

def test_code_tool(tmp_path):
    f_path = tmp_path / "test_file.py"
    code_content = "print('hello test')"

    # create_code_file
    res = CodeTool.create_code_file.invoke({"filename": str(f_path), "code": code_content})
    assert "Success" in res
    assert f_path.read_text(encoding="utf-8") == code_content

    # invalid create_code_file
    assert "Error" in CodeTool.create_code_file.invoke({"filename": "", "code": code_content})

    # read_file
    read_res = CodeTool.read_file.invoke({"filename": str(f_path)})
    assert read_res == code_content

    # invalid read_file
    assert "Error" in CodeTool.read_file.invoke({"filename": ""})

    # display_covered_testing
    cases = ["Test 1", "Test 2"]
    disp = CodeTool.display_covered_testing.invoke({"test_cases": cases})
    assert "1. Test 1" in disp
    assert "2. Test 2" in disp
