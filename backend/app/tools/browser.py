"""Safe browser fetch abstraction."""

from urllib.parse import urlparse

from app.tools.base import Tool


class BrowserTool(Tool):
    name, description, permission = (
        "browser",
        "Fetch a public HTTPS page through an injected browser client.",
        "browser:read",
    )
    parameters = {"url": "https URL"}

    async def execute(self, arguments: dict, context: dict) -> dict:
        url = str(arguments["url"])
        parsed = urlparse(url)
        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.hostname in {"localhost", "127.0.0.1"}
        ):
            raise ValueError("Only public HTTPS URLs are allowed.")
        client = context.get("browser_client")
        if client is None:
            raise RuntimeError("No browser client is configured.")
        result = await client.get(url)
        return {"url": url, "content": result, "summary": f"Fetched {url}."}
