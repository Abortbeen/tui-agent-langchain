"""Model switching command."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.agent.core import AgentRunner
    from tui_agent.commands.registry import CommandRegistry


async def model_command(*args, **context) -> str:
    """Switch the active LLM model.

    Usage: /model [provider] [model_name]
    Examples:
        /model                     - Show current model and available options
        /model openai gpt-4o      - Switch to OpenAI GPT-4o
        /model anthropic claude-sonnet-4-20250514 - Switch to Claude
        /model ollama llama3.1    - Switch to local Ollama
    """
    agent: AgentRunner | None = context.get("agent")
    if agent is None:
        return "Error: Agent not available."

    if not args:
        from tui_agent.llm.registry import list_providers, list_models, list_available_providers

        lines = [f"**Current model:** {agent.provider_name}:{agent.model_name}\n"]
        lines.append("**Available providers:**\n")

        available = list_available_providers()
        for provider in list_providers():
            status = "✅" if provider in available else "❌ (no API key)"
            lines.append(f"  {status} **{provider}**")
            for model in list_models(provider):
                lines.append(f"      - {model}")
            lines.append("")

        lines.append("Usage: `/model <provider> <model>`")
        return "\n".join(lines)

    if len(args) < 2:
        return "Usage: /model <provider> <model_name>\nExample: /model openai gpt-4o"

    provider, model = args[0], args[1]
    try:
        agent.switch_model(provider, model)
        return f"Switched to **{provider}:{model}**"
    except Exception as e:
        return f"Error switching model: {e}"


def register(registry: CommandRegistry) -> None:
    """Register the model command."""
    registry.register(
        name="model",
        description="Switch LLM provider and model.",
        handler=model_command,
        usage="[provider] [model]",
    )
