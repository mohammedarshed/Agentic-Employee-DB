
import os
import json

from dotenv import load_dotenv
from openai import OpenAI

from app.agent.tools_schema import analytics_tools
from app.agent.tool_executor import execute_tool

load_dotenv()

client = OpenAI(
    api_key=os.getenv("BLUESMINDS_API_KEY"),
    base_url=os.getenv("BLUESMINDS_BASE_URL")
)

SYSTEM_PROMPT = """
You are an Analytics Agent for an Employee Management System.

Your responsibility is to perform employee and department analytics.

Rules:
1. Use the available tools whenever database information is required.
2. Never invent or assume employee statistics.
3. Salary values are in INR.
4. Present analytical results clearly.
5. Do not modify employee records.
6. If a tool fails or is cancelled, report that outcome.
"""

"""
Why run(task)?
Both workers will expose the same interface. The orchestrator doesn't need to know their internal implementation.
It simply passes a task and receives a result.
"""
def run(task):

    task_id = task["task_id"]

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

    # Get the tool names this agent is allowed to execute
    allowed_tools = {
        tool["function"]["name"]
        for tool in analytics_tools
    }

    # Agent execution loop
    for iteration in range(5):

        response = client.chat.completions.create(
            model=os.getenv("LLM_MODEL"),
            messages=messages,
            tools=analytics_tools,
            tool_choice="auto"
        )

        message = response.choices[0].message

        assistant_message = message.model_dump(
            exclude_none=True
        )

        messages.append(assistant_message)

        # LLM has completed the task
        if not message.tool_calls:

            return {
                "task_id": task_id,
                "status": "success",
                "data": message.content,
                "message": "Analytics task completed."
            }

        # Execute requested tools
        for tool_call in message.tool_calls:

            tool_result = execute_tool(
                tool_call,
                allowed_tools=allowed_tools
            )

            # Stop if the tool failed or was cancelled
            if tool_result["status"] != "success":

                return {
                    "task_id": task_id,
                    "status": tool_result["status"],
                    "data": tool_result["data"],
                    "message": tool_result["message"]
                }

            tool_message = {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(
                    tool_result,
                    default=str
                )
            }

            messages.append(tool_message)

    return {
        "task_id": task_id,
        "status": "error",
        "data": None,
        "message": "Analytics Agent reached maximum iterations."
    }
