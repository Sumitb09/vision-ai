# Multi-Agent Collaboration

The collaboration runtime is organized around `SupervisorAgent`, a dynamic
`AgentRegistry`, an asynchronous `AgentBus`, and a concurrency-safe
`SharedWorkspace`. Every marketplace agent implements lifecycle methods:
initialize, plan, execute, observe, reflect, report, and shutdown.

The supervisor creates a DAG from the goal and available image/document/browser/
computer context. Independent nodes execute in parallel; dependent reasoning waits
for observations. Results include confidence and are stored in shared workspace and
the existing user-scoped memory repository. Conflicting same-domain summaries are
reported and resolved by confidence; failures are included transparently in the final
answer for recovery/replanning by a subsequent request.

Built-in specialists are Vision, Research, Coding, Memory, Browser, Document,
Computer, Planning, Reasoning, and Voice agents. New remote marketplace agents are
added with `POST /api/v1/agents/register`, requiring only a name and approved HTTPS
endpoint that accepts task/context JSON and returns success/output/confidence.

Use `POST /api/v1/agents/run` for a final result, `POST /stream` for SSE planning,
delegation, agent status, partial output, and final events, `/status` for lifecycle
state, and `/history` for user-scoped collaboration history. Agent duration and
outcomes are published as Prometheus metrics.
