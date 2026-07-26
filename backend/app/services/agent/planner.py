"""Safe heuristic planner mapping user intents to registered tools."""

import re

from app.services.agent.models import AgentPlan, AgentTask


class Planner:
    """Create deterministic, inspectable plans without hidden tool calls."""

    def create_plan(self, request: str) -> AgentPlan:
        """Decompose common requests into tool tasks; default to search for research."""
        text = request.lower()
        tasks: list[AgentTask] = []
        if any(
            word in text
            for word in ("pdf", "image", "screenshot", "document", "receipt", "invoice")
        ):
            tool = (
                "ocr"
                if any(word in text for word in ("pdf", "receipt", "invoice", "text"))
                else "vision"
            )
            tasks.append(
                AgentTask(id="analyze", tool_name=tool, arguments={"query": request})
            )
        if any(word in text for word in ("calculate", "sum", "multiply", "divide")):
            expression = re.search(r"[0-9][0-9 +\-*/().]*", request)
            tasks.append(
                AgentTask(
                    id="calculate",
                    tool_name="calculator",
                    arguments={
                        "expression": expression.group().strip() if expression else "0"
                    },
                )
            )
        if any(word in text for word in ("time", "date", "today")):
            tasks.append(AgentTask(id="datetime", tool_name="datetime", arguments={}))
        if not tasks:
            tasks.append(
                AgentTask(
                    id="research", tool_name="search", arguments={"query": request}
                )
            )
        return AgentPlan(goal=request, tasks=tasks)
