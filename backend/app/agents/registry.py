"""Dynamic marketplace registry for specialized collaboration agents."""

from app.agents.lifecycle import (
    BaseAgent,
    BrowserAgent,
    CodingAgent,
    ComputerAgent,
    DocumentAgent,
    MemoryAgent,
    PlanningAgent,
    ReasoningAgent,
    ResearchAgent,
    VisionAgent,
    VoiceAgent,
)


class AgentRegistry:
    """Register, discover, initialize, and inspect agents by stable name."""

    def __init__(self, agents: list[BaseAgent] | None = None) -> None:
        items = agents or [
            VisionAgent(),
            ResearchAgent(),
            CodingAgent(),
            MemoryAgent(),
            BrowserAgent(),
            DocumentAgent(),
            ComputerAgent(),
            PlanningAgent(),
            ReasoningAgent(),
            VoiceAgent(),
        ]
        self._agents = {agent.name: agent for agent in items}

    def register(self, agent: BaseAgent) -> None:
        """Add a marketplace agent; names must be unique."""
        if agent.name in self._agents:
            raise ValueError(f"Agent already registered: {agent.name}")
        self._agents[agent.name] = agent

    def get(self, name: str) -> BaseAgent:
        """Resolve a registered agent by name."""
        return self._agents[name]

    async def initialize(self) -> None:
        """Initialize all agents concurrently."""
        import asyncio

        await asyncio.gather(*(agent.initialize() for agent in self._agents.values()))

    def status(self) -> list[dict[str, str]]:
        """Return inspectable marketplace status metadata."""
        return [
            {"name": name, "status": agent.status.value}
            for name, agent in sorted(self._agents.items())
        ]
