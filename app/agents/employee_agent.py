
import os
import json

from dotenv import load_dotenv
from openai import OpenAI

from app.agent.tools_schema import employee_tools
from app.agent.tool_executor import execute_tool


# Load environment variables
load_dotenv()


# Initialize OpenAI-compatible client
client = OpenAI(
    api_key=os.getenv("BLUESMINDS_API_KEY"),
    base_url=os.getenv("BLUESMINDS_BASE_URL")
)


# Employee Agent instructions
SYSTEM_PROMPT = """
You are an Employee Management Agent.

Your responsibility is employee record management.

Capabilities:
1. Retrieve all employees.
2. Find an employee by ID.
3. Find employees by salary.
4. Update employee salary.
5. Add new employees.

Rules:
1. Use tools whenever employee database information is required.
2. Never invent employee information.
3. Salary values are in INR.
4. Convert LPA into annual INR.
   Example: 12 LPA = 1200000.
5. Never claim a write operation succeeded unless
   the tool confirms success.
6. Never perform write operations unless explicitly requested.
7. Clearly report cancelled operations.
8. Present employee information clearly.
"""


def run(task):

    task_id = task["task_id"]

    try:

        # Prepare messages for this task
        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": (
                    f"Task: {task['description']}\n"
                    f"Input: {json.dumps(task['input'])}"
                )
            }
        ]

        # Identify tools this agent is allowed to execute
        allowed_tools = {
            tool["function"]["name"]
            for tool in employee_tools
        }

        # Agent execution loop
        for iteration in range(5):

            print(
                f"\nEmployee Agent - "
                f"LLM iteration: {iteration + 1}"
            )

            response = client.chat.completions.create(
                model=os.getenv("LLM_MODEL"),
                messages=messages,
                tools=employee_tools,
                tool_choice="auto"
            )

            message = response.choices[0].message

            # Append LLM response to conversation
            assistant_message = message.model_dump(
                exclude_none=True
            )

            messages.append(assistant_message)

            # Check whether LLM completed the task
            if not message.tool_calls:

                return {
                    "task_id": task_id,
                    "status": "success",
                    "data": message.content,
                    "message": "Employee task completed."
                }

            # Execute requested tools
            for tool_call in message.tool_calls:

                tool_result = execute_tool(
                    tool_call,
                    allowed_tools=allowed_tools
                )

                # Stop execution if tool failed or was cancelled
                if tool_result["status"] != "success":

                    return {
                        "task_id": task_id,
                        "status": tool_result["status"],
                        "data": tool_result["data"],
                        "message": tool_result["message"]
                    }

                # Send tool result back to the LLM
                tool_message = {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(
                        tool_result,
                        default=str
                    )
                }

                messages.append(tool_message)

        # Maximum iterations reached
        return {
            "task_id": task_id,
            "status": "error",
            "data": None,
            "message": (
                "Employee Agent reached maximum iterations."
            )
        }

    except Exception as error:

        print(f"Employee Agent error: {error}")

        return {
            "task_id": task_id,
            "status": "error",
            "data": None,
            "message": str(error)
        }
