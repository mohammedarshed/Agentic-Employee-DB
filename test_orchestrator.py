from app.agents.orchestrator import validate_plan, resolve_task_input

things to do before joining
agentic systems
architecture
A2A communicatoin
Memory management in AI systems

test_plan = {
        "tasks": [
            {
                "task_id": "T1",
                "agent": "employee_agent",
                "description": "Find employee 101",
                "input": {
                    "employee_id": 101
                },
                "depends_on": []
            },
            {
                "task_id": "T2",
                "agent": "analytics_agent",
                "description": "Analyse the employee's department",
                "input": {
                    "department_id": {
                        "from_task": "T1",
                        "from_field": "department_id"
                    }
                },
                "depends_on": ["T1"]
            }
        ]
    }

validate_plan(test_plan)

previous_results = {
    "T1": {
        "task_id": "T1",
        "status": "success",
        "data": {
            "employee_id": 101,
            "department_id": 2,
            "annual_salary": 1500000
        },
        "message": "Employee found."
    }
}

task_t2 = {
    "task_id": "T2",
    "agent": "analytics_agent",
    "description": "Analyse employee department",
    "input": {
        "department_id": {
            "from_task": "T1",
            "from_field": "department_id"
        },
        "employee_id": {
            "from_task": "T1",
            "from_field": "employee_id"
        }
    },
    "depends_on": ["T1"]
}

resolved = resolve_task_input(
    task_t2,
    previous_results
)

print(resolved)
