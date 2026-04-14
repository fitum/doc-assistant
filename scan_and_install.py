#!/usr/bin/env python3
"""
Scan a root directory for git repositories, install the pre-push hook on any
that are missing it, and optionally run the full documentation suite.

Called automatically on Windows login (via the Startup folder).
Run manually with --generate-docs to bootstrap documentation on existing repos.

Usage:
  python scan_and_install.py                        # install hooks only
  python scan_and_install.py --generate-docs        # install + generate docs
  python scan_and_install.py --root C:\\other\\path  # custom scan root
"""

import argparse
import subprocess
import sys
from pathlib import Path

DOC_ASSISTANT_DIR = Path(__file__).parent.resolve()
DEFAULT_ROOT = Path.home() / "Projects"


def find_git_repos(root: Path, max_depth: int = 4) -> list[Path]:
    """Return all git repository roots under `root`, up to `max_depth` levels deep."""
    repos: list[Path] = []
    try:
        for git_dir in root.rglob(".git"):
            if not git_dir.is_dir():
                continue
            # Check depth (rglob gives everything; prune deep finds)
            relative = git_dir.relative_to(root)
            if len(relative.parts) > max_depth:
                continue
            repo_root = git_dir.parent
            if (repo_root / ".git" / "config").exists():
                repos.append(repo_root)
    except PermissionError:
        pass
    return sorted(repos)


def hook_is_ours(hook_path: Path) -> bool:
    """Return True if the hook was installed by doc-assistant."""
    try:
        return hook_path.exists() and "doc-assistant" in hook_path.read_text(encoding="utf-8")
    except OSError:
        return False


def install_hook(repo: Path) -> bool:
    """Install the pre-push hook into repo. Returns True on success."""
    result = subprocess.run(
        [sys.executable, str(DOC_ASSISTANT_DIR / "install_hook.py"), str(repo)],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def generate_docs(repo: Path) -> None:
    """Run the full documentation suite for repo (blocking)."""
    log_file = repo / ".doc-assistant.log"
    print(f"  Generating docs for {repo.name}  (log: {log_file})")
    for task in ("docs", "guide", "changelog"):
        subprocess.run(
            [sys.executable, str(DOC_ASSISTANT_DIR / "main.py"), task, str(repo)],
            stdout=open(log_file, "a"),
            stderr=subprocess.STDOUT,
        )
    subprocess.run(
        [sys.executable, str(DOC_ASSISTANT_DIR / "build_docs.py"), str(repo)],
        stdout=open(log_file, "a"),
        stderr=subprocess.STDOUT,
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scan for git repos and install the doc-assistant hook",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=DEFAULT_ROOT,
        help=f"Directory to scan (default: {DEFAULT_ROOT})",
    )
    parser.add_argument(
        "--generate-docs",
        action="store_true",
        help="Also run documentation generation on repos that have no docs yet",
    )
    args = parser.parse_args()

    root: Path = args.root.resolve()
    if not root.exists():
        print(f"Scan root not found: {root}")
        sys.exit(1)

    repos = find_git_repos(root)
    if not repos:
        print(f"No git repositories found under {root}")
        return

    print(f"Found {len(repos)} git repo(s) under {root}\n")

    installed = []
    already_ok = []
    failed = []

    for repo in repos:
        hook_path = repo / ".git" / "hooks" / "pre-push"
        if hook_is_ours(hook_path):
            already_ok.append(repo)
        else:
            print(f"  Installing hook in {repo.name}...")
            if install_hook(repo):
                installed.append(repo)
            else:
                failed.append(repo)

    print(f"\nHook status:")
    print(f"  Already installed : {len(already_ok)}")
    print(f"  Newly installed   : {len(installed)}")
    if failed:
        print(f"  Failed            : {len(failed)}")
        for r in failed:
            print(f"    - {r}")

    if args.generate_docs:
        needs_docs = [
            r for r in repos
            if not (r / "docs").exists() and not (r / "CHANGELOG.md").exists()
        ]
        if needs_docs:
            print(f"\nGenerating docs for {len(needs_docs)} repo(s) with no documentation yet:")
            for repo in needs_docs:
                generate_docs(repo)
        else:
            print("\nAll repos already have documentation — skipping generation.")

    print("\nDone.")


if __name__ == "__main__":
    main()
