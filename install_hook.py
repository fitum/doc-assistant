#!/usr/bin/env python3
"""Install the doc-assistant pre-push hook into any git project."""

import argparse
import sys
from pathlib import Path

# Bash script written into .git/hooks/pre-push
HOOK_TEMPLATE = """\
#!/bin/bash
# doc-assistant pre-push hook
# Installed by: {doc_assistant_dir}/install_hook.py
# To uninstall: python install_hook.py <project> --uninstall

PROJECT_DIR=$(git rev-parse --show-toplevel)
DOC_ASSISTANT_DIR="{doc_assistant_dir}"
LOG_FILE="$PROJECT_DIR/.doc-assistant.log"

echo ""
echo "[doc-assistant] Push detected — generating docs, guides, changelog, and HTML..."
echo "[doc-assistant] Log: $LOG_FILE"
echo ""

# Run all tasks sequentially in the background so the push is not blocked
(
    python "$DOC_ASSISTANT_DIR/main.py" docs      "$PROJECT_DIR" && \\
    python "$DOC_ASSISTANT_DIR/main.py" guide     "$PROJECT_DIR" && \\
    python "$DOC_ASSISTANT_DIR/main.py" changelog "$PROJECT_DIR" && \\
    python "$DOC_ASSISTANT_DIR/build_docs.py"     "$PROJECT_DIR"
) >> "$LOG_FILE" 2>&1 &

echo "[doc-assistant] All tasks started in background (PID $!)"
echo "[doc-assistant] Check progress:  tail -f \\"$LOG_FILE\\""
echo ""

exit 0
"""


def to_bash_path(p: Path) -> str:
    """Convert a Windows absolute path to a forward-slash path Git Bash understands."""
    parts = p.parts
    # C:\foo\bar  →  /c/foo/bar
    if len(parts) >= 1 and parts[0].endswith(":\\"):
        drive = parts[0][0].lower()
        rest = "/".join(parts[1:])
        return f"/{drive}/{rest}"
    return str(p).replace("\\", "/")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Install the doc-assistant pre-push hook into a git project",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  python install_hook.py C:\\Users\\matju\\Projects\\HouseHold
  python install_hook.py C:\\Users\\matju\\Projects\\HouseHold --tasks changelog docs
  python install_hook.py C:\\Users\\matju\\Projects\\HouseHold --tasks changelog --uninstall
        """,
    )
    parser.add_argument("project", help="Path to the git project")
    parser.add_argument(
        "--uninstall",
        action="store_true",
        help="Remove the hook from the project",
    )
    args = parser.parse_args()

    project = Path(args.project).resolve()
    git_dir = project / ".git"
    hooks_dir = git_dir / "hooks"
    hook_path = hooks_dir / "pre-push"

    if not git_dir.exists():
        print(f"Error: '{project}' is not a git repository.", file=sys.stderr)
        sys.exit(1)

    # --- Uninstall ---
    if args.uninstall:
        if hook_path.exists():
            hook_path.unlink()
            print(f"Hook removed from: {project}")
        else:
            print("No hook found to remove.")
        return

    # --- Install ---
    hooks_dir.mkdir(exist_ok=True)

    doc_assistant_dir = to_bash_path(Path(__file__).parent.resolve())

    hook_path.write_text(
        HOOK_TEMPLATE.format(doc_assistant_dir=doc_assistant_dir),
        encoding="utf-8",
        newline="\n",
    )

    # Make executable (required on Unix; harmless on Windows)
    hook_path.chmod(hook_path.stat().st_mode | 0o111)

    print(f"Hook installed:  {hook_path}")
    print(f"Tasks on push:   docs -> guides -> changelog -> HTML build")
    print(f"Project:         {project}")
    print(f"Logs written to: {project / '.doc-assistant.log'}")
    print()
    print("Every 'git push' in this project will now trigger the doc assistant.")
    print(f"To uninstall:  python install_hook.py \"{project}\" --uninstall")


if __name__ == "__main__":
    main()
