# doc-assistant

> Claude-powered documentation that writes itself — on every `git push`.

doc-assistant is a CLI tool that uses the [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk) to automatically generate technical documentation, user guides, and changelogs for any software project. Hook it into your git workflow once and never write boilerplate docs again.

## How it works

```
git push
  └─ pre-push hook (background)
       ├─ python main.py docs      .   →  docs/  +  mkdocs.yml
       ├─ python main.py guide     .   →  docs/guides/
       ├─ python main.py changelog .   →  CHANGELOG.md
       └─ python build_docs.py     .   →  site/index.html
```

Each task spawns a Claude agent with a task-specific system prompt. The agent explores the project with `Read`, `Glob`, `Grep`, and `Bash` tools, then writes Markdown files with `Write`. All tasks run in a detached background shell so your push is never blocked.

## Features

- **Three task modes** — `docs`, `guide`, `changelog`
- **Per-repo hook** — `install_hook.py` for targeted installation
- **System-wide setup** — `setup_global.py` covers every repo in `~/Projects` via `core.hooksPath`
- **Batch bootstrapper** — `scan_and_install.py --generate-docs` for existing repos
- **Windows Startup scanner** — silently hooks newly cloned repos on every login
- **MkDocs Material site** — `build_docs.py` produces a polished HTML site with dark mode, Mermaid diagrams, and code copy buttons

## Installation

```bash
git clone https://github.com/your-org/doc-assistant.git
cd doc-assistant
pip install -r requirements.txt
export ANTHROPIC_API_KEY="sk-ant-api03-..."
```

## Usage

```bash
# Generate docs for any project
python main.py docs      /path/to/project
python main.py guide     /path/to/project
python main.py changelog /path/to/project

# Build HTML site
python build_docs.py /path/to/project

# Install git hook (auto-runs on every push)
python install_hook.py /path/to/project

# One-time global setup (Windows)
python setup_global.py
```

Custom request:

```bash
python main.py docs /path/to/project "Document only the authentication module"
python main.py guide /path/to/project "Write a Docker deployment guide"
python main.py changelog /path/to/project "Generate changelog for the last 5 commits"
```

## Requirements

| Package | Purpose |
|---|---|
| `claude-agent-sdk` | Claude agent runner |
| `anyio` | Async runtime |
| `mkdocs` | HTML site builder |
| `mkdocs-material` | Material theme |
| `pymdown-extensions` | Mermaid, tabs, syntax highlighting |

## Documentation

Full documentation lives in [`docs/`](docs/) and is built into `site/index.html` by `build_docs.py`.

| Page | Contents |
|---|---|
| [Architecture](docs/architecture.md) | System design, component diagram, data flow |
| [Configuration](docs/configuration.md) | All options, env vars, defaults |
| [API Reference](docs/api/index.md) | Every public function with signatures and examples |
| [Getting Started](docs/guides/getting-started.md) | Step-by-step installation and first run |

## License

MIT
