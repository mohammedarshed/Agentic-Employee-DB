
from app.agents.registry import AGENT_REGISTRY

def is_input_reference(value):
    """
    Identify a reference to data produced by another task.
    Example:
    {
        "from_task": "T1",
        "from_field": "department_id"
    }
    """
    return (
        isinstance(value, dict)
        and ("from_task" in value or "from_field" in value)
    )


def validate_plan(plan):

    # 1. Validate the overall plan structure
    if not isinstance(plan, dict):
        raise ValueError("Execution plan must be a dictionary.")

    tasks = plan.get("tasks")

    if not isinstance(tasks, list) or not tasks:
        raise ValueError("Execution plan must contain a non-empty tasks list.")

    task_ids = set()
    tasks_by_id = {}

    # 2. Validate individual tasks
    for task in tasks:

        if not isinstance(task, dict):
            raise ValueError("Every task must be a dictionary.")

        required_fields = {
            "task_id",
            "agent",
            "description",
            "input",
            "depends_on"
        }

        missing_fields = required_fields - task.keys()

        if missing_fields:
            raise ValueError(
                f"Task is missing fields: {missing_fields}"
            )

        task_id = task["task_id"]
        agent = task["agent"]

        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("Every task must have a non-empty string task_id.")

        if task_id in task_ids:
            raise ValueError(f"Duplicate task_id: {task_id}")

        task_ids.add(task_id)

        if agent not in AGENT_REGISTRY:
            raise ValueError(f"Unknown agent: {agent}")

        if not isinstance(task["description"], str) or not task["description"].strip():
            raise ValueError(f"Task {task_id} has an invalid description.")

        if not isinstance(task["input"], dict):
            raise ValueError(f"Task {task_id}: input must be a dictionary.")

        dependencies = task["depends_on"]

        if not isinstance(dependencies, list):
            raise ValueError(f"Task {task_id}: depends_on must be a list.")

        if not all(isinstance(dep, str) for dep in dependencies):
            raise ValueError(f"Task {task_id}: dependencies must be task ID strings.")

        if len(dependencies) != len(set(dependencies)):
            raise ValueError(f"Task {task_id} has duplicate dependencies.")

        if task_id in dependencies:
            raise ValueError(f"Task {task_id} cannot depend on itself.")

        tasks_by_id[task_id] = task

    # 3. Validate that every dependency exists
    for task_id, task in tasks_by_id.items():

        for dependency in task["depends_on"]:

            if dependency not in tasks_by_id:
                raise ValueError(
                    f"Task {task_id} depends on unknown task: {dependency}"
                )

    # 4. Validate input references
    for task_id, task in tasks_by_id.items():

        for input_name, value in task["input"].items():

            if is_input_reference(value):

                if set(value.keys()) != {"from_task", "from_field"}:
                    raise ValueError(
                        f"Task {task_id}, input '{input_name}': "
                        "reference must contain exactly from_task and from_field."
                    )

                source_task = value["from_task"]
                source_field = value["from_field"]

                if not isinstance(source_task, str) or not source_task:
                    raise ValueError(
                        f"Task {task_id}: invalid from_task reference."
                    )

                if not isinstance(source_field, str) or not source_field:
                    raise ValueError(
                        f"Task {task_id}: invalid from_field reference."
                    )

                if source_task not in task["depends_on"]:
                    raise ValueError(
                        f"Task {task_id} references {source_task}, "
                        "but does not declare it as a dependency."
                    )

    # 5. Detect dependency cycles using DFS
    visited = set()
    visiting = set()

    def detect_cycle(task_id):

        if task_id in visiting:
            raise ValueError(
                f"Dependency cycle detected involving task: {task_id}"
            )

        if task_id in visited:
            return

        visiting.add(task_id)

        for dependency in tasks_by_id[task_id]["depends_on"]:
            detect_cycle(dependency)

        visiting.remove(task_id)
        visited.add(task_id)

    for task_id in tasks_by_id:
        detect_cycle(task_id)

    print("Execution plan validation successful.")

    return True


def resolve_task_input(task, results):

    resolved_input = {}

    for input_name, value in task["input"].items():

        # Is this input referencing another task's output?
        if is_input_reference(value):

            source_task_id = value["from_task"]
            source_field = value["from_field"]

            # Retrieve the previous task's result
            source_result = results.get(source_task_id)

            if source_result is None:
                raise ValueError(
                    f"Result for task {source_task_id} not found."
                )

            # Only successful tasks can provide data
            if source_result["status"] != "success":
                raise ValueError(
                    f"Task {source_task_id} did not complete successfully."
                )

            source_data = source_result["data"]

            if not isinstance(source_data, dict):
                raise ValueError(
                    f"Task {source_task_id} did not return structured data."
                )

            # Check whether the requested field exists
            if source_field not in source_data:
                raise ValueError(
                    f"Field '{source_field}' not found "
                    f"in task {source_task_id} output."
                )

            # Replace reference with actual value
            resolved_input[input_name] = source_data[source_field]

        else:
            # Preserve literal inputs
            resolved_input[input_name] = value

    return resolved_input


def resolve_task_input(task, results):

    resolved_input = {}

    for input_name, value in task["input"].items():

        # Is this input referencing another task's output?
        if is_input_reference(value):

            source_task_id = value["from_task"]
            source_field = value["from_field"]

            # Retrieve the previous task's result
            source_result = results.get(source_task_id)

            if source_result is None:
                raise ValueError(
                    f"Result for task {source_task_id} not found."
                )

            # Only successful tasks can provide data
            if source_result["status"] != "success":
                raise ValueError(
                    f"Task {source_task_id} did not complete successfully."
                )

            source_data = source_result["data"]

            if not isinstance(source_data, dict):
                raise ValueError(
                    f"Task {source_task_id} did not return structured data."
                )

            # Check whether the requested field exists
            if source_field not in source_data:
                raise ValueError(
                    f"Field '{source_field}' not found "
                    f"in task {source_task_id} output."
                )

            # Replace reference with actual value
            resolved_input[input_name] = source_data[source_field]

        else:
            # Preserve literal inputs
            resolved_input[input_name] = value

    return resolved_input
