"""Retrieval tool backed by agent long-term memory."""

from app.tools.base import Tool


class RAGTool(Tool):
    name, description, permission = (
        "rag",
        "Retrieve relevant persisted user facts and documents.",
        "rag:execute",
    )
    parameters = {"query": "string"}

    async def execute(self, arguments: dict, context: dict) -> dict:
        memory = context["memory"]
        user_id = context["user_id"]
        items = await memory.search(user_id, str(arguments["query"]), limit=8)
        return {"items": items, "summary": f"Retrieved {len(items)} memory item(s)."}
