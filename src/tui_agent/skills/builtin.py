"""Built-in skills that ship with the agent."""

from __future__ import annotations

from tui_agent.skills.registry import Skill, get_skills_registry


def register_builtin_skills() -> None:
    """Register all built-in skills."""
    registry = get_skills_registry()

    registry.register(Skill(
        name="commit",
        description="Create a git commit with AI-generated message",
        aliases=["gc"],
        prompt_template=(
            "Review the current git diff (staged and unstaged changes) and create a git commit.\n\n"
            "Steps:\n"
            "1. Run `git status` and `git diff` to see all changes\n"
            "2. Run `git diff --staged` to see staged changes\n"
            "3. If nothing is staged, suggest which files to stage\n"
            "4. Draft a concise, descriptive commit message following conventional commits style\n"
            "5. Show the proposed commit message and ask for confirmation\n"
            "6. Run `git commit -m '<message>'`\n\n"
            "{args}"
        ),
    ))

    registry.register(Skill(
        name="debug",
        description="Debug an error or issue",
        aliases=["fix"],
        prompt_template=(
            "Help debug the following issue. Be systematic:\n\n"
            "1. Understand the error/symptom described\n"
            "2. Search for relevant code using grep/glob\n"
            "3. Read the relevant files to understand context\n"
            "4. Identify the root cause\n"
            "5. Propose and implement a fix\n"
            "6. Verify the fix works\n\n"
            "Issue: {args}"
        ),
    ))

    registry.register(Skill(
        name="review",
        description="Review code changes or a specific file",
        aliases=["cr"],
        prompt_template=(
            "Perform a thorough code review:\n\n"
            "1. If no specific file given, review the current git diff\n"
            "2. Check for:\n"
            "   - Logic errors and edge cases\n"
            "   - Security vulnerabilities\n"
            "   - Performance issues\n"
            "   - Code style and readability\n"
            "   - Missing error handling\n"
            "   - Test coverage gaps\n"
            "3. Provide specific, actionable feedback\n"
            "4. Rate severity: critical / warning / suggestion\n\n"
            "{args}"
        ),
    ))

    registry.register(Skill(
        name="test",
        description="Write or run tests",
        aliases=["t"],
        prompt_template=(
            "Help with testing:\n\n"
            "1. Identify the testing framework used in this project\n"
            "2. If asked to write tests, create comprehensive test cases covering:\n"
            "   - Happy path\n"
            "   - Edge cases\n"
            "   - Error conditions\n"
            "3. If asked to run tests, execute them and analyze results\n"
            "4. Suggest improvements to test coverage\n\n"
            "{args}"
        ),
    ))

    registry.register(Skill(
        name="explain",
        description="Explain code or a concept",
        aliases=["ex"],
        prompt_template=(
            "Explain the following clearly and concisely:\n\n"
            "1. Read the relevant code/files\n"
            "2. Explain what it does, how it works, and why\n"
            "3. Highlight key design decisions\n"
            "4. Note any potential issues or improvements\n\n"
            "{args}"
        ),
    ))

    registry.register(Skill(
        name="refactor",
        description="Refactor code for better quality",
        aliases=["rf"],
        prompt_template=(
            "Refactor the specified code:\n\n"
            "1. Read and understand the current implementation\n"
            "2. Identify code smells and improvement opportunities\n"
            "3. Apply refactoring while preserving behavior:\n"
            "   - Extract methods/functions\n"
            "   - Reduce complexity\n"
            "   - Improve naming\n"
            "   - Remove duplication\n"
            "4. Verify the refactored code works correctly\n\n"
            "{args}"
        ),
    ))

    registry.register(Skill(
        name="doc",
        description="Generate or improve documentation",
        aliases=["docs"],
        prompt_template=(
            "Help with documentation:\n\n"
            "1. Read the relevant code\n"
            "2. Generate or improve documentation including:\n"
            "   - Function/class docstrings\n"
            "   - README sections\n"
            "   - API documentation\n"
            "   - Usage examples\n"
            "3. Follow the project's existing documentation style\n\n"
            "{args}"
        ),
    ))

    registry.register(Skill(
        name="search",
        description="Search the codebase for patterns",
        aliases=["find", "s"],
        prompt_template=(
            "Search the codebase thoroughly:\n\n"
            "1. Use glob to find relevant files\n"
            "2. Use grep to search for patterns\n"
            "3. Read relevant files for context\n"
            "4. Summarize findings clearly\n\n"
            "Search for: {args}"
        ),
    ))

    registry.register(Skill(
        name="init",
        description="Initialize or scaffold a new project/feature",
        aliases=["scaffold", "new"],
        prompt_template=(
            "Help initialize or scaffold:\n\n"
            "1. Understand what needs to be created\n"
            "2. Check existing project structure and conventions\n"
            "3. Create necessary files and directories\n"
            "4. Set up configuration files\n"
            "5. Add boilerplate code following project patterns\n\n"
            "{args}"
        ),
    ))

    registry.register(Skill(
        name="remember",
        description="Save a note to persistent memory (AGENT.md)",
        aliases=["note", "memo"],
        prompt_template=(
            "Save the following to the project's AGENT.md memory file:\n\n"
            "1. Read the existing AGENT.md if it exists\n"
            "2. Append the new note with a timestamp\n"
            "3. Keep the file organized with clear sections\n"
            "4. Confirm what was saved\n\n"
            "Note to save: {args}"
        ),
    ))
