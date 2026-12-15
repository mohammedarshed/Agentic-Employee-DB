from app.agents.employee_agent import run

task = {
    "task_id": "T1",
    "description": (
        "Calculate average salary and employee count "
        "for each department."
    ),
    "input": {}
}

result = run(task)

print(result)