import json
from app.agents.supervisor import generate_plan

user_input = (
    "Find employee 101 and calculate the average salary by department."
)

plan = generate_plan(user_input)

print(json.dumps(plan, indent=4))