#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
One-time setup that makes doc-assistant fully automatic for every project:

  1. core.hooksPath  -- global git hook fires on every repo (init AND clone)
  2. init.templateDir -- belt-and-suspenders fallback for `git init`
  3. Scans ~/Projects for existing repos and installs hooks + generates docs
  4. Creates a Windows Startup entry so the scanner runs silently on every login

Run once:
  python setup_global.py
"""

import subprocess
import sys
from pathlib import Path

DOC_ASSISTANT_DIR = Path(__file__).parent.resolve()

# ── Git Bash-style path (forward slashes, /c/ drive prefix) ───────────────────

def to_bash_path(p: Path) -> str:
    """Convert a Windows absolute path to a Git Bash forward-slash path."""
    parts = p.parts
    if parts and parts[0].endswith(":\\"):
        return "/" + parts[0][0].lower() + "/" + "/".join(parts[1:])
    return str(p).replace("\\", "/")


# ── Hook script templates ──────────────────────────────────────────────────────

# Written to ~/.git-hooks/pre-push  (used by core.hooksPath -- covers ALL repos)
GLOBAL_HOOK = """\
#!/bin/bash
# doc-assistant global pre-push hook
# Managed by: {doc_assistant_dir}/setup_global.py

# Guard against recursive hook calls (triggered by the auto-commit below)
[ -n "$DOC_ASSISTANT_RUNNING" ] && exit 0
export DOC_ASSISTANT_RUNNING=1

# Force UTF-8 so Python doesn't crash on Windows cp1250 terminals or file-redirected output
export PYTHONIOENCODING=utf-8

PROJECT_DIR=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
DOC_ASSISTANT_DIR="{doc_assistant_dir}"
PROJECTS_ROOT="{projects_root}"
LOG_FILE="$PROJECT_DIR/.doc-assistant.log"

# Only run for repos inside the user's Projects directory
case "$PROJECT_DIR" in
    "$PROJECTS_ROOT"*)
        ;;   # project is inside Projects root -- continue
    *)
        exit 0  # skip anything outside (system repos, node_modules, etc.)
        ;;
esac

# Safety: skip if doc-assistant main.py is missing
[ -f "$DOC_ASSISTANT_DIR/main.py" ] || exit 0

echo ""
echo "[doc-assistant] Push detected -- generating docs, guides, changelog, and HTML..."
echo "[doc-assistant] Log: $LOG_FILE"
echo ""

# Determine current remote and branch for the auto-push
REMOTE=$(git remote | head -1)
BRANCH=$(git rev-parse --abbrev-ref HEAD)

(
    python "$DOC_ASSISTANT_DIR/main.py" docs      "$PROJECT_DIR" && \\
    python "$DOC_ASSISTANT_DIR/main.py" guide     "$PROJECT_DIR" && \\
    python "$DOC_ASSISTANT_DIR/main.py" changelog "$PROJECT_DIR" && \\
    python "$DOC_ASSISTANT_DIR/build_docs.py"     "$PROJECT_DIR" && \\
    cd "$PROJECT_DIR" && \\
    git add docs/ site/ CHANGELOG.md mkdocs.yml 2>/dev/null ; \\
    if ! git diff --staged --quiet 2>/dev/null; then
        git commit --no-verify -m "docs: auto-update $(date +%Y-%m-%d)" >> "$LOG_FILE" 2>&1 && \\
        git push "$REMOTE" "$BRANCH" --no-verify >> "$LOG_FILE" 2>&1 && \\
        echo "[doc-assistant] Docs committed and pushed to $REMOTE/$BRANCH" >> "$LOG_FILE"
    else
        echo "[doc-assistant] No doc changes to commit." >> "$LOG_FILE"
    fi
) >> "$LOG_FILE" 2>&1 &

echo "[doc-assistant] All tasks started in background (PID $!)"
echo "[doc-assistant] Check progress:  tail -f \\"$LOG_FILE\\""
echo ""

exit 0
"""

# Written to ~/.git-templates/hooks/pre-push  (templateDir fallback)
TEMPLATE_HOOK = """\
#!/bin/bash
# doc-assistant template hook (installed via init.templateDir)
# For repos created with `git init` -- global hook via core.hooksPath is the primary mechanism.

[ -n "$DOC_ASSISTANT_RUNNING" ] && exit 0
export DOC_ASSISTANT_RUNNING=1

PROJECT_DIR=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
DOC_ASSISTANT_DIR="{doc_assistant_dir}"
LOG_FILE="$PROJECT_DIR/.doc-assistant.log"

[ -f "$DOC_ASSISTANT_DIR/main.py" ] || exit 0

echo ""
echo "[doc-assistant] Push detected -- generating docs, guides, changelog, and HTML..."
echo "[doc-assistant] Log: $LOG_FILE"
echo ""

REMOTE=$(git remote | head -1)
BRANCH=$(git rev-parse --abbrev-ref HEAD)

(
    python "$DOC_ASSISTANT_DIR/main.py" docs      "$PROJECT_DIR" && \\
    python "$DOC_ASSISTANT_DIR/main.py" guide     "$PROJECT_DIR" && \\
    python "$DOC_ASSISTANT_DIR/main.py" changelog "$PROJECT_DIR" && \\
    python "$DOC_ASSISTANT_DIR/build_docs.py"     "$PROJECT_DIR" && \\
    cd "$PROJECT_DIR" && \\
    git add docs/ site/ CHANGELOG.md mkdocs.yml 2>/dev/null ; \\
    if ! git diff --staged --quiet 2>/dev/null; then
        git commit --no-verify -m "docs: auto-update $(date +%Y-%m-%d)" >> "$LOG_FILE" 2>&1 && \\
        git push "$REMOTE" "$BRANCH" --no-verify >> "$LOG_FILE" 2>&1 && \\
        echo "[doc-assistant] Docs committed and pushed to $REMOTE/$BRANCH" >> "$LOG_FILE"
    else
        echo "[doc-assistant] No doc changes to commit." >> "$LOG_FILE"
    fi
) >> "$LOG_FILE" 2>&1 &

echo "[doc-assistant] All tasks started in background (PID $!)"
echo "[doc-assistant] Check progress:  tail -f \\"$LOG_FILE\\""
echo ""

exit 0
"""

# Silent VBScript launcher -- placed in Windows Startup folder so the scanner
# runs on every login without showing a console window.
STARTUP_VBS = '''\
\' doc-assistant startup scanner
\' Runs scan_and_install.py silently on every Windows login.
Set WshShell = CreateObject("WScript.Shell")
WshShell.Run "python ""{scanner}"" --root ""{projects_root}""", 0, False
'''


# ── Helpers ────────────────────────────────────────────────────────────────────

def write_hook(path: Path, content: str) -> None:
    """Write a bash hook script to path and make it executable."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    path.chmod(path.stat().st_mode | 0o111)


def git_config(key: str, value: str) -> None:
    """Set a global git config key, printing a warning on failure."""
    result = subprocess.run(
        ["git", "config", "--global", key, value],
        capture_output=True, text=True, check=False,
    )
    if result.returncode != 0:
        print(f"  Warning: could not set {key}: {result.stderr.strip()}")


# ── Steps ──────────────────────────────────────────────────────────────────────

def step_global_hook() -> None:
    """1. core.hooksPath -- fires for every repo regardless of init/clone."""
    print("1. Setting up global git hook (core.hooksPath)...")
    hooks_dir = Path.home() / ".git-hooks"
    write_hook(
        hooks_dir / "pre-push",
        GLOBAL_HOOK.format(
            doc_assistant_dir=to_bash_path(DOC_ASSISTANT_DIR),
            projects_root=to_bash_path(Path.home() / "Projects"),
        ),
    )
    git_config("core.hooksPath", str(hooks_dir))
    print(f"   Hook: {hooks_dir / 'pre-push'}")
    print(f"   git config --global core.hooksPath = {hooks_dir}")


def step_template_dir() -> None:
    """2. init.templateDir -- belt-and-suspenders for `git init`."""
    print("2. Setting up git init template (init.templateDir)...")
    templates_dir = Path.home() / ".git-templates"
    write_hook(
        templates_dir / "hooks" / "pre-push",
        TEMPLATE_HOOK.format(doc_assistant_dir=to_bash_path(DOC_ASSISTANT_DIR)),
    )
    git_config("init.templateDir", str(templates_dir))
    print(f"   Template: {templates_dir / 'hooks' / 'pre-push'}")


def step_startup_scanner() -> None:
    """3. Windows Startup entry -- scanner runs silently on every login."""
    print("3. Installing Windows Startup entry for the repo scanner...")
    startup_dir = (
        Path.home()
        / "AppData" / "Roaming" / "Microsoft" / "Windows"
        / "Start Menu" / "Programs" / "Startup"
    )
    vbs_path = startup_dir / "doc-assistant-scanner.vbs"
    scanner = DOC_ASSISTANT_DIR / "scan_and_install.py"
    projects_root = Path.home() / "Projects"
    vbs_path.write_text(
        STARTUP_VBS.format(
            scanner=str(scanner).replace("\\", "\\\\"),
            projects_root=str(projects_root).replace("\\", "\\\\"),
        ),
        encoding="utf-8",
    )
    print(f"   Startup script: {vbs_path}")
    print("   The scanner will run silently on every Windows login.")


def step_scan_existing() -> None:
    """4. Scan existing repos: install hooks + generate initial documentation."""
    print("4. Scanning existing projects...")
    result = subprocess.run(
        [
            sys.executable,
            str(DOC_ASSISTANT_DIR / "scan_and_install.py"),
            "--root", str(Path.home() / "Projects"),
            "--generate-docs",
        ],
        check=False,
    )
    if result.returncode != 0:
        print("   Warning: scanner exited with errors (check output above).")


def step_self_document() -> None:
    """5. Generate documentation for doc-assistant itself."""
    print("5. Generating documentation for doc-assistant itself...")
    log = DOC_ASSISTANT_DIR / ".doc-assistant.log"
    for task in ("docs", "guide", "changelog"):
        with open(log, "a", encoding="utf-8") as log_fh:
            subprocess.run(
                [sys.executable, str(DOC_ASSISTANT_DIR / "main.py"), task, str(DOC_ASSISTANT_DIR)],
                stdout=log_fh,
                stderr=subprocess.STDOUT,
                check=False,
            )
    with open(log, "a", encoding="utf-8") as log_fh:
        subprocess.run(
            [sys.executable, str(DOC_ASSISTANT_DIR / "build_docs.py"), str(DOC_ASSISTANT_DIR)],
            stdout=log_fh,
            stderr=subprocess.STDOUT,
            check=False,
        )
    site = DOC_ASSISTANT_DIR / "site" / "index.html"
    print(f"   Doc-assistant docs: file:///{site.as_posix()}")


# ── Main ───────────────────────────────────────────────────────────────────────

def main() -> None:
    """Run all setup steps to make doc-assistant fully automatic."""
    print("doc-assistant global setup\n" + "=" * 40)

    step_global_hook()
    print()
    step_template_dir()
    print()
    step_startup_scanner()
    print()
    step_scan_existing()
    print()
    step_self_document()

    print()
    print("=" * 40)
    print("Setup complete.")
    print()
    print("Every git push in ~/Projects will now automatically generate:")
    print("  - Technical documentation  (docs/)")
    print("  - User guides              (docs/guides/)")
    print("  - Changelog                (CHANGELOG.md)")
    print("  - HTML site                (site/index.html)")
    print()
    print("New repos (git init AND git clone) are covered automatically.")
    print("Existing repos are handled on every Windows login.")


if __name__ == "__main__":
    main()
