"""Search provider abstraction tool."""

from app.tools.base import Tool


class SearchTool(Tool):
    name, description, permission = (
        "search",
        "Search through an injected approved search backend.",
        "search:execute",
    )
    parameters = {"query": "string"}

    async def execute(self, arguments: dict, context: dict) -> dict:
        backend = context.get("search_backend")
        if backend is None:
            raise RuntimeError("No search backend is configured.")
        results = await backend.search(str(arguments["query"]))
        return {"results": results, "summary": f"Found {len(results)} result(s)."}
