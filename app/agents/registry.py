from app.agents.employee_agent import run as employee_agent_run
from app.agents.analytics_agent import run as analytics_agent_run


AGENT_REGISTRY = {
    "employee_agent": employee_agent_run,
    "analytics_agent": analytics_agent_run
}
