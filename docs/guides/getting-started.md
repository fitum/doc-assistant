# Getting Started

By the end of this guide you will have **doc-assistant** installed, configured, and generating polished documentation for a real project — and optionally running automatically on every `git push`.

---

## Quick reference

| Goal | Command |
|---|---|
| Generate technical docs | `python main.py docs /path/to/project` |
| Generate user guides | `python main.py guide /path/to/project` |
| Generate changelog | `python main.py changelog /path/to/project` |
| Build HTML site | `python build_docs.py /path/to/project` |
| Install git hook | `python install_hook.py /path/to/project` |
| System-wide setup (Windows) | `python setup_global.py` |

---

## Prerequisites

| Requirement | Minimum version | How to check |
|---|---|---|
| Python | 3.11 | `python --version` |
| pip | bundled with Python | `pip --version` |
| Git | Any recent release | `git --version` |
| Anthropic API key | — | [console.anthropic.com](https://console.anthropic.com) |
| Internet access | — | The Claude Agent SDK calls the Anthropic API |

!!! warning "Windows users"
    All hook scripts are Bash. Use **Git Bash** (installed with Git for Windows) when running
    `install_hook.py`, `setup_global.py`, or triggering a push that fires the hook.
    Plain Python commands (`main.py`, `build_docs.py`) work fine from PowerShell or CMD.

---

## Step 1 — Install doc-assistant

1. Clone the repository and enter the project directory:

    ```bash
    git clone https://github.com/your-org/doc-assistant.git
    cd doc-assistant
    ```

2. Install Python dependencies:

    ```bash
    pip install -r requirements.txt
    ```

    **Expected output:**
    ```
    Successfully installed anyio-... claude-agent-sdk-...
                             mkdocs-... mkdocs-material-... pymdown-extensions-...
    ```

!!! tip "Use a virtual environment"
    Keeps doc-assistant's dependencies isolated from your system Python.
    ```bash
    python -m venv .venv
    source .venv/bin/activate         # Linux / macOS / Git Bash
    .venv\Scripts\Activate.ps1        # Windows PowerShell
    .venv\Scripts\activate.bat        # Windows CMD

    pip install -r requirements.txt
    ```

---

## Step 2 — Configure

### 2a. Set your API key (required)

The Claude Agent SDK reads `ANTHROPIC_API_KEY` from the environment. Set it once per session, or add it to your shell profile for persistence.

=== "Linux / macOS"
    ```bash
    export ANTHROPIC_API_KEY="sk-ant-api03-..."
    ```
    Add to `~/.bashrc` or `~/.zshrc` to make it permanent.

=== "Windows PowerShell"
    ```powershell
    $Env:ANTHROPIC_API_KEY = "sk-ant-api03-..."
    ```
    Add to `$PROFILE` to make it permanent.

=== "Windows CMD"
    ```cmd
    set ANTHROPIC_API_KEY=sk-ant-api03-...
    ```

**Verify the key is visible to the current shell:**

```bash
echo $ANTHROPIC_API_KEY          # Linux / macOS / Git Bash
echo $Env:ANTHROPIC_API_KEY      # PowerShell
```

Expected output: your key starting with `sk-ant-`.

### 2b. Optional — customise what the agent produces

doc-assistant's behaviour is controlled by three plain-Markdown **prompt files** in the `prompts/` folder. No Python changes required.

| File | Controls |
|---|---|
| `prompts/docs.md` | Technical docs — structure, section requirements, diagram rules |
| `prompts/guides.md` | User guides — writing style, screenshot rules, guide sections |
| `prompts/changelog.md` | Changelog — categories, format, git-range rules |

Edit any prompt file and re-run the corresponding task to regenerate with your changes:

```bash
# Example: add a "Security considerations" section requirement to technical docs
#  → edit prompts/docs.md, then:
python main.py docs /path/to/project
```

Advanced agent options (e.g., raising the `max_turns` limit for very large projects) are set in
`main.py`. See [Configuration](../configuration.md) for the full reference.

---

## Step 3 — First run

Point `main.py` at any git project on your machine. The examples below use doc-assistant itself
(`.`) so you can run them immediately without a separate target project.

### Generate technical documentation

```bash
python main.py docs .
```

**Expected output:**
```
Generating technical documentation for: C:/Users/you/Projects/doc-assistant
Task: Explore the project structure and generate comprehensive technical documentation...

------------------------------------------------------------
Session: sess_01AbCdEfGhIjKlMn...

------------------------------------------------------------

Done. Stop reason: end_turn

Summary:
Files written:
  - docs/index.md
  - docs/architecture.md
  - docs/configuration.md
  - docs/api/index.md
  - mkdocs.yml
```

### Generate user guides

```bash
python main.py guide .
```

Writes `docs/guides/getting-started.md`, `docs/guides/usage.md`, and related guides.

### Generate a changelog

```bash
python main.py changelog .
```

Writes `CHANGELOG.md` in [Keep a Changelog](https://keepachangelog.com) format, grouping entries by version with **Added / Changed / Fixed / Removed** categories.

<div class="screenshot-placeholder">
  📷 Screenshot: Terminal showing the three `python main.py` commands completing, each printing a session ID followed by "Done. Stop reason: end_turn".
</div>

!!! tip "Focus on a specific area"
    Pass a third argument to aim the agent at a particular module, audience, or git range:
    ```bash
    # Technical docs — authentication module only
    python main.py docs /path/to/project "Document only the authentication module"

    # Guide — Linux production deployment
    python main.py guide /path/to/project "Write a deployment guide for Linux production servers"

    # Changelog — last five commits only
    python main.py changelog /path/to/project "Generate changelog for the last 5 commits"

    # Architecture diagram — specific flow
    python main.py docs /path/to/project \
        "Produce an architecture overview with a Mermaid sequence diagram for the login flow"
    ```

---

## Step 4 — Build and preview the HTML site

```bash
python build_docs.py .
```

**Expected output:**
```
[build_docs] Building HTML for 'doc-assistant' (8 pages)...
[build_docs] Done. Open: file:///C:/Users/you/Projects/doc-assistant/site/index.html
```

Open the printed URL in your browser to view the full documentation site — Material theme
with dark/light toggle, Mermaid diagrams, and code-copy buttons included.

<div class="screenshot-placeholder">
  📷 Screenshot: Browser showing the generated MkDocs Material site with navigation tabs for Home, Architecture, Configuration, API Reference, and Guides.
</div>

!!! tip "Live preview with hot reload"
    While editing Markdown files manually, run:
    ```bash
    cd /path/to/project
    mkdocs serve
    ```
    Browse to `http://127.0.0.1:8000` — the page refreshes automatically on every file save.

---

## Step 5 — Basic usage examples

The three task modes combine in different ways depending on your goal.

### Generate a full documentation set from scratch

```bash
PROJECT=/path/to/my-app

python main.py docs      $PROJECT
python main.py guide     $PROJECT
python main.py changelog $PROJECT
python build_docs.py     $PROJECT
```

Open `$PROJECT/site/index.html` when complete.

### Refresh only the changelog after a sprint

```bash
python main.py changelog /path/to/my-app "Generate changelog for commits since v2.3.0"
python build_docs.py /path/to/my-app
```

### Document a single module without touching existing docs

```bash
python main.py docs /path/to/my-app "Document only the src/payments/ module; do not modify other files"
```

### Call `run_assistant` from your own Python scripts

```python
import anyio
import sys

sys.path.insert(0, "/path/to/doc-assistant")
from main import run_assistant

# Generate a guide with a custom request
anyio.run(
    run_assistant,
    "/path/to/my-app",                         # project_path
    "guide",                                   # task: "docs" | "guide" | "changelog"
    "Write a Docker deployment guide",         # custom request (or None for default)
)
```

---

## Step 6 (Optional) — Automate with a git hook

### Per-repository

Install the hook once into any project. Every `git push` from that repo then runs all three
generation tasks in the background:

```bash
python install_hook.py /path/to/your/project
```

**Expected output:**
```
Hook installed:  C:/Users/you/Projects/MyApp/.git/hooks/pre-push
Tasks on push:   docs -> guides -> changelog -> HTML build
Project:         C:/Users/you/Projects/MyApp
Logs written to: C:/Users/you/Projects/MyApp/.doc-assistant.log

Every 'git push' in this project will now trigger the doc assistant.
To uninstall:  python install_hook.py "C:/Users/you/Projects/MyApp" --uninstall
```

After installation, push any branch:

```bash
cd /path/to/your/project
git push
```

**Expected push output:**
```
[doc-assistant] Push detected — generating docs, guides, changelog, and HTML...
[doc-assistant] Log: C:/Users/you/Projects/MyApp/.doc-assistant.log
[doc-assistant] All tasks started in background (PID 12345)
[doc-assistant] Check progress:  tail -f ".doc-assistant.log"
```

The push completes immediately. When background tasks finish the log will show:

```
[build_docs] Done. Open: file:///C:/Users/you/Projects/MyApp/site/index.html
[doc-assistant] Docs committed and pushed to origin/main
```

!!! info "What the hook commits automatically"
    After generation, the hook runs:
    ```bash
    git add docs/ site/ CHANGELOG.md mkdocs.yml
    git commit --no-verify -m "docs: auto-update YYYY-MM-DD"
    git push <remote> <branch> --no-verify
    ```
    If your branch has push protection rules (e.g. requires a PR), the auto-commit push
    will fail silently — check `.doc-assistant.log` for details, and remove the auto-push
    line from the hook if needed.

### System-wide setup — Windows (one command covers all repos)

Run **once** to hook every current and future repository under `~/Projects`:

```bash
python setup_global.py
```

This performs five steps in sequence:

1. Sets `git config --global core.hooksPath ~/.git-hooks` — fires on every repo.
2. Sets `git config --global init.templateDir ~/.git-templates` — covers `git init`.
3. Installs a VBScript in the Windows Startup folder so newly cloned repos are hooked on every login.
4. Scans `~/Projects`, installs hooks, and generates docs for repos that have none yet.
5. Generates documentation for doc-assistant itself.

**Expected output:**
```
doc-assistant global setup
========================================
1. Setting up global git hook (core.hooksPath)...
   Hook: C:\Users\you\.git-hooks\pre-push
   git config --global core.hooksPath = C:\Users\you\.git-hooks
...
Setup complete.

Every git push in ~/Projects will now automatically generate:
  - Technical documentation  (docs/)
  - User guides              (docs/guides/)
  - Changelog                (CHANGELOG.md)
  - HTML site                (site/index.html)
```

---

## Next steps

| Guide | What it covers |
|---|---|
| [Usage](usage.md) | All task modes, custom requests, log monitoring, batch operations, programmatic API |
| [Troubleshooting](troubleshooting.md) | API key errors, missing packages, hook not firing, Windows-specific issues |
| [Configuration](../configuration.md) | Full reference for `TASK_CONFIG`, agent options, prompt files, scan & install flags |
| [Architecture](../architecture.md) | How the agent, hooks, and build pipeline fit together |
