"""Cost tracking for LLM API usage."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from tui_agent.config import Config


@dataclass
class UsageRecord:
    """A single usage record."""

    input_tokens: int = 0
    output_tokens: int = 0
    input_cost: float = 0.0
    output_cost: float = 0.0


class CostTracker:
    """Tracks token usage and estimated costs across the session.

    Computes costs based on the current model's pricing from config.
    """

    def __init__(self, config: Config) -> None:
        """Initialize the cost tracker.

        Args:
            config: Application config (for model pricing info).
        """
        self.config = config
        self.total_input_tokens: int = 0
        self.total_output_tokens: int = 0
        self.total_input_cost: float = 0.0
        self.total_output_cost: float = 0.0
        self.records: list[UsageRecord] = []

    def add_usage(self, input_tokens: int, output_tokens: int) -> UsageRecord:
        """Record token usage and compute cost.

        Args:
            input_tokens: Number of input/prompt tokens.
            output_tokens: Number of output/completion tokens.

        Returns:
            The UsageRecord for this call.
        """
        input_per_m, output_per_m = self.config.get_cost_per_million()

        input_cost = (input_tokens / 1_000_000) * input_per_m
        output_cost = (output_tokens / 1_000_000) * output_per_m

        record = UsageRecord(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            input_cost=input_cost,
            output_cost=output_cost,
        )

        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens
        self.total_input_cost += input_cost
        self.total_output_cost += output_cost
        self.records.append(record)

        return record

    def get_summary(self) -> dict[str, Any]:
        """Get a summary of all usage and costs.

        Returns:
            Dictionary with token counts and cost breakdowns.
        """
        return {
            "input_tokens": self.total_input_tokens,
            "output_tokens": self.total_output_tokens,
            "total_tokens": self.total_input_tokens + self.total_output_tokens,
            "input_cost": self.total_input_cost,
            "output_cost": self.total_output_cost,
            "total_cost": self.total_input_cost + self.total_output_cost,
            "num_requests": len(self.records),
        }

    @property
    def total_cost(self) -> float:
        """Return total estimated cost in USD."""
        return self.total_input_cost + self.total_output_cost

    def reset(self) -> None:
        """Reset all tracking data."""
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_input_cost = 0.0
        self.total_output_cost = 0.0
        self.records.clear()
