# doc-assistant

**doc-assistant** is a Claude-powered CLI tool that automatically generates comprehensive technical documentation, user guides, and changelogs for any software project. It hooks into your git workflow so documentation is always in sync with your code — running silently in the background on every `git push`.

## Key Features

- **Three generation tasks** — technical docs, user guides, and changelogs, each driven by a carefully crafted system prompt
- **Git pre-push integration** — documentation updates automatically on every push; your push completes immediately while generation runs in the background
- **Auto-commit & push** — after generation, the hook commits the new docs (`docs: auto-update YYYY-MM-DD`) and pushes them back, keeping the repo permanently in sync without manual commits
- **Recursive-hook guard** — `DOC_ASSISTANT_RUNNING=1` prevents the auto-push from re-triggering the hook
- **MkDocs-ready output** — produces a full `mkdocs.yml` and `docs/` tree that builds into a polished Material-themed HTML site
- **Zero-friction global setup** — one `setup_global.py` run covers all current and future repos under your Projects folder via `git config --global core.hooksPath`
- **Windows Startup scanner** — a background VBScript launcher ensures new repos are hooked silently on every login
- **Batch bootstrap** — `scan_and_install.py --generate-docs` generates initial docs for every existing repo in one command

## Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.11+ |
| pip packages | `claude-agent-sdk`, `anyio`, `mkdocs`, `mkdocs-material`, `pymdown-extensions` |
| Claude API key | Set as `ANTHROPIC_API_KEY` environment variable |
| Git | Any recent version (Git Bash on Windows) |
| OS | Windows (primary), Linux/macOS (hook scripts are Bash — work on any platform) |

## Quick Start

```bash
# 1. Clone and enter the project
git clone https://github.com/your-org/doc-assistant.git
cd doc-assistant

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Set your Anthropic API key
export ANTHROPIC_API_KEY="sk-ant-..."   # Linux/macOS/Git Bash
# $Env:ANTHROPIC_API_KEY="sk-ant-..."  # PowerShell

# 4. Generate documentation for any project
python main.py docs      /path/to/your/project
python main.py guide     /path/to/your/project
python main.py changelog /path/to/your/project

# 5. Build the HTML site
python build_docs.py /path/to/your/project
# Then open: /path/to/your/project/site/index.html
```

> For one-time system-wide setup (auto-hooks on every repo), see [Getting Started](guides/getting-started.md).

<div class="screenshot-placeholder">
  📷 Screenshot: Terminal output showing doc-assistant running the "docs" task and printing a session ID followed by a "Done. Stop reason: end_turn" summary.
</div>
