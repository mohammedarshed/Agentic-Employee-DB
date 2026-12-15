
import os
import json

from dotenv import load_dotenv
from openai import OpenAI

from app.agents.contracts import ExecutionPlan


load_dotenv()


client = OpenAI(
    api_key=os.getenv("BLUESMINDS_API_KEY"),
    base_url=os.getenv("BLUESMINDS_BASE_URL")
)


SYSTEM_PROMPT = """
You are the Supervisor of an Employee Management
multi-agent system.

Your responsibility is to understand the user's request
and generate an execution plan.

You have two workers:

1. employee_agent
   Responsibilities:
   - Retrieve all employees.
   - Find employees by ID.
   - Find employees by salary.
   - Add employees.
   - Update employee salaries.

2. analytics_agent
   Responsibilities:
   - Calculate average salary by department.
   - Calculate department-wise employee counts.
   - Perform employee and department analytics.

RULES:

1. Select the appropriate worker based on the task.
2. Never assign analytics tasks to employee_agent.
3. Never assign employee CRUD tasks to analytics_agent.
4. A task must have a unique task_id.
5. Use depends_on when a task requires the result
   of another task.
6. Independent tasks must have an empty depends_on list.
7. Do not invent employee IDs or other input values.
8. If information is missing, do not invent it.
   Create a task only when it can be executed safely.
9. Do not generate Python code or SQL queries.
10. Generate only valid JSON.

OUTPUT FORMAT:

{
    "tasks": [
        {
            "task_id": "T1",
            "agent": "employee_agent",
            "description": "Find employee with ID 101",
            "input": {
                "employee_id": 101
            },
            "depends_on": []
        }
    ]
}

Return only the JSON execution plan.
"""


def generate_plan(user_input):

    try:

        response = client.chat.completions.create(
            model=os.getenv("LLM_MODEL"),
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": user_input
                }
            ],
            response_format={
                "type": "json_object"
            }
        )

        content = response.choices[0].message.content

        plan = json.loads(content)

        return plan

    except Exception as error:

        print(f"Supervisor error: {error}")

        raise

"""
Python's TypedDict does not automatically validate the LLM response at runtime. 
The Orchestrator will perform that validation.
"""