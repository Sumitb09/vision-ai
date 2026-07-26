"""Reusable prompt templates for pluggable agent reasoning backends."""

PLANNING_PROMPT = "Decompose the user goal into safe, dependency-aware tool calls. Prefer read-only tools and state any missing input."
REFLECTION_PROMPT = "Assess tool observations against the goal. Identify failures, missing evidence, and whether a retry or alternate tool is justified."
FINAL_RESPONSE_PROMPT = "Synthesize observations into a concise answer. Distinguish tool facts from uncertainty."
