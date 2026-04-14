# Getting Started

By the end of this guide you will have **doc-assistant** installed, connected to the Anthropic API, generating documentation for a real project, and — optionally — running automatically on every `git push`.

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
    All hook scripts are Bash. You must use **Git Bash** (installed with Git for Windows) when running `install_hook.py`, `setup_global.py`, or triggering a push that fires the hook.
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

    **Expected output** — pip installs five packages:
    ```
    Successfully installed anyio-... claude-agent-sdk-... mkdocs-...
                             mkdocs-material-... pymdown-extensions-...
    ```

!!! tip "Use a virtual environment"
    Keeps doc-assistant's dependencies isolated from your system Python.
    ```bash
    python -m venv .venv
    source .venv/bin/activate        # Linux / macOS / Git Bash
    .venv\Scripts\activate           # Windows CMD
    .venv\Scripts\Activate.ps1       # Windows PowerShell

    pip install -r requirements.txt
    ```

---

## Step 2 — Set your API key

The Claude Agent SDK reads `ANTHROPIC_API_KEY` from the environment automatically. Set it once per session, or add it to your shell profile to make it permanent.

=== "Linux / macOS"
    ```bash
    export ANTHROPIC_API_KEY="sk-ant-api03-..."
    ```
    Add to `~/.bashrc` or `~/.zshrc` for persistence.

=== "Windows PowerShell"
    ```powershell
    $Env:ANTHROPIC_API_KEY = "sk-ant-api03-..."
    ```
    Add to `$PROFILE` for persistence.

=== "Windows CMD"
    ```cmd
    set ANTHROPIC_API_KEY=sk-ant-api03-...
    ```

**Verify the key is set:**

```bash
echo $ANTHROPIC_API_KEY          # Linux / macOS / Git Bash
echo $Env:ANTHROPIC_API_KEY      # PowerShell
```

Expected output: your key starting with `sk-ant-`.

---

## Step 3 — Generate your first documentation

Point `main.py` at any git project on your machine. The examples below use the doc-assistant project itself (`.`), so you can run them immediately without a separate target project.

1. Generate technical documentation (`docs/`, `mkdocs.yml`):

    ```bash
    python main.py docs .
    ```

2. Generate user guides (`docs/guides/`):

    ```bash
    python main.py guide .
    ```

3. Generate a changelog (`CHANGELOG.md`):

    ```bash
    python main.py changelog .
    ```

**Expected output for each command:**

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

<div class="screenshot-placeholder">
  📷 Screenshot: Terminal showing the three `python main.py` commands completing, each printing a session ID followed by "Done. Stop reason: end_turn".
</div>

!!! tip "Custom requests"
    Pass a third argument to focus the agent on a specific part of your project:
    ```bash
    python main.py docs /path/to/project "Document only the authentication module"
    python main.py guide /path/to/project "Write a Docker deployment guide"
    python main.py changelog /path/to/project "Generate changelog for the last 5 commits"
    ```

---

## Step 4 — Build the HTML site

```bash
python build_docs.py .
```

**Expected output:**
```
[build_docs] Building HTML for 'doc-assistant' (8 pages)...
[build_docs] Done. Open: file:///C:/Users/you/Projects/doc-assistant/site/index.html
```

Open the printed URL in your browser to view the full documentation site — Material theme with dark mode, Mermaid diagrams, and code-copy buttons included.

<div class="screenshot-placeholder">
  📷 Screenshot: Browser showing the generated MkDocs Material site with navigation tabs for Home, Architecture, Configuration, API Reference, and Guides.
</div>

!!! tip "Live preview during editing"
    ```bash
    mkdocs serve
    ```
    Opens a local server at `http://127.0.0.1:8000` that auto-reloads when you save any Markdown file.

---

## Step 5 (Optional) — Automate with a git hook

### Per-repository hook

Install the hook once into any project. Every `git push` from that repo will then run all three tasks in the background:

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

After installation, push any branch to verify:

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

The push completes immediately; generation runs in the background.

### System-wide setup (Windows — one command covers all repos)

Run **once** to automatically hook every current and future repository under `~/Projects`:

```bash
python setup_global.py
```

This performs five steps:

1. Sets `git config --global core.hooksPath ~/.git-hooks` so the hook fires in every repo.
2. Sets `git config --global init.templateDir ~/.git-templates` as a fallback for `git init`.
3. Installs a VBScript in your Windows Startup folder so newly cloned repos are picked up on every login.
4. Scans `~/Projects`, installs hooks, and generates docs for repos that have none yet.
5. Generates documentation for doc-assistant itself.

---

## Next steps

| Guide | What it covers |
|---|---|
| [Usage](usage.md) | All task modes, custom requests, log monitoring, batch operations |
| [Troubleshooting](troubleshooting.md) | Common errors and how to fix them |
| [Configuration](../configuration.md) | Full reference for `TASK_CONFIG`, agent options, prompt files |
| [Architecture](../architecture.md) | How the agent, hooks, and build pipeline fit together |
