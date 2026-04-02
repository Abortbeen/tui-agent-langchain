"""Entry point for the TUI Code Agent."""

import argparse
import sys


def main() -> None:
    """Parse CLI arguments and launch the TUI agent application."""
    parser = argparse.ArgumentParser(
        prog="tui-agent",
        description="An open-source, multi-model terminal coding agent built on LangChain.",
    )
    parser.add_argument(
        "--model",
        "-m",
        type=str,
        default=None,
        help="Model to use (e.g. claude-sonnet-4-20250514, gpt-4o, gemini-2.0-flash)",
    )
    parser.add_argument(
        "--provider",
        "-p",
        type=str,
        default=None,
        choices=["anthropic", "openai", "google", "ollama"],
        help="LLM provider to use",
    )
    parser.add_argument(
        "--cwd",
        type=str,
        default=None,
        help="Working directory (defaults to current directory)",
    )
    parser.add_argument(
        "--no-permissions",
        action="store_true",
        help="Disable permission prompts (auto-approve all tool calls)",
    )
    parser.add_argument(
        "--version",
        "-v",
        action="version",
        version=f"%(prog)s {_get_version()}",
    )

    args = parser.parse_args()

    # Import here to avoid slow startup for --help/--version
    from tui_agent.app import TUIAgentApp
    from tui_agent.config import Config

    config = Config(
        model=args.model,
        provider=args.provider,
        cwd=args.cwd,
        auto_approve=args.no_permissions,
    )

    app = TUIAgentApp(config=config)
    app.run()


def _get_version() -> str:
    """Get package version."""
    try:
        from tui_agent import __version__

        return __version__
    except ImportError:
        return "0.1.0"


if __name__ == "__main__":
    main()
