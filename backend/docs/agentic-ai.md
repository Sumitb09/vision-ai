# Agentic AI

The agent pipeline is `request -> planner -> permissioned tool execution ->
observation -> reflection -> response`. Plans are explicit dependency graphs;
independent tasks execute concurrently, each has timeout and retry limits, and
dependent work is cancelled if a prerequisite fails.

All tools expose name, description, JSON-style parameters, and a required
permission. The server only invokes tools included in the request permission set.
Terminal execution is disabled by default; browser, search, and email require
injected approved backends. Filesystem access is confined to an explicit workspace.

Use `POST /api/v1/agent/chat` or `/execute` with a bearer token and body
`{"message":"..."}`. Use `POST /stream` for SSE events (`planning`, `tool`,
`final`) or `/stream/ws?access_token=<jwt>` for WebSocket streaming. `POST /tools`
lists available tool metadata and `GET /history` reads user-scoped short-term memory.

Working and short-term history use Redis where available. Durable facts,
preferences, documents, conversations, and tool outputs are stored in PostgreSQL
through `agent_memories`; migration `d9e7a12c349a` creates this table.
