#!/usr/bin/env python3
"""Documentation Assistant -- generates docs, guides, and changelogs for any project."""

import argparse
import io
import sys
from pathlib import Path

# Force UTF-8 output on Windows (prevents cp1250 UnicodeEncodeError).
# Must also handle encoding=None, which occurs when stdout is redirected to a file.
if not sys.stdout.encoding or sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if not sys.stderr.encoding or sys.stderr.encoding.lower() != "utf-8":
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import anyio
from claude_agent_sdk import query, ClaudeAgentOptions, ResultMessage, SystemMessage

PROMPTS_DIR = Path(__file__).parent / "prompts"

TASK_CONFIG = {
    "docs": {
        "prompt_file": "docs.md",
        "tools": ["Read", "Write", "Glob", "Grep", "Bash"],
        "description": "technical documentation",
        "default_request": (
            "Explore the project structure and generate comprehensive technical documentation. "
            "Include module overviews, API references, and create or update the README."
        ),
    },
    "guide": {
        "prompt_file": "guides.md",
        "tools": ["Read", "Write", "Glob", "Grep", "Bash"],
        "description": "instructions/guide",
        "default_request": (
            "Explore the project and create a clear getting-started guide covering "
            "installation, configuration, and basic usage with examples."
        ),
    },
    "changelog": {
        "prompt_file": "changelog.md",
        "tools": ["Read", "Write", "Bash"],
        "description": "changelog",
        "default_request": (
            "Analyze the git history and generate a CHANGELOG.md following the "
            "Keep a Changelog format, grouping changes by version with Added, "
            "Changed, Fixed, and Removed categories."
        ),
    },
}


def load_prompt(filename: str) -> str:
    path = PROMPTS_DIR / filename
    if not path.exists():
        print(f"Error: prompt file not found: {path}", file=sys.stderr)
        sys.exit(1)
    return path.read_text(encoding="utf-8")


async def run_assistant(project_path: str, task: str, user_request: str) -> None:
    config = TASK_CONFIG[task]
    system_prompt = load_prompt(config["prompt_file"])

    project = Path(project_path).resolve()
    if not project.exists():
        print(f"Error: project path does not exist: {project}", file=sys.stderr)
        sys.exit(1)

    print(f"\nGenerating {config['description']} for: {project}")
    print(f"Task: {user_request}\n")
    print("-" * 60)

    async for message in query(
        prompt=user_request,
        options=ClaudeAgentOptions(
            cwd=str(project),
            allowed_tools=config["tools"],
            permission_mode="acceptEdits",
            system_prompt=system_prompt,
            max_turns=60,
        ),
    ):
        if isinstance(message, ResultMessage):
            print("\n" + "-" * 60)
            print(f"\nDone. Stop reason: {message.stop_reason}")
            if message.result:
                print(f"\nSummary:\n{message.result}")
        elif isinstance(message, SystemMessage) and message.subtype == "init":
            session_id = message.data.get("session_id", "unknown")
            print(f"Session: {session_id}\n")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Documentation Assistant -- generate docs, guides, and changelogs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  python main.py docs /path/to/project
  python main.py docs /path/to/project "Document only the authentication module"
  python main.py guide /path/to/project "Write a deployment guide for production"
  python main.py changelog /path/to/project
  python main.py changelog /path/to/project "Generate changelog for the last 5 commits"
        """,
    )
    parser.add_argument(
        "task",
        choices=list(TASK_CONFIG.keys()),
        help="Type of documentation to generate",
    )
    parser.add_argument(
        "project",
        help="Path to the project directory",
    )
    parser.add_argument(
        "request",
        nargs="?",
        default=None,
        help="Specific documentation request (uses a sensible default if omitted)",
    )

    args = parser.parse_args()
    user_request = args.request or TASK_CONFIG[args.task]["default_request"]

    anyio.run(run_assistant, args.project, args.task, user_request)


if __name__ == "__main__":
    main()
