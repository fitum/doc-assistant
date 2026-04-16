# API Reference

This page documents every public function, constant, and module in doc-assistant.

---

## `main.py`

The CLI entrypoint and agent orchestrator.

### `TASK_CONFIG`

```python
TASK_CONFIG: dict[str, dict]
```

Top-level configuration mapping. Keys are the valid task names (`"docs"`, `"guide"`, `"changelog"`). Each value is a dictionary with keys `prompt_file`, `tools`, `description`, and `default_request`.

See [Configuration → Task Configuration](../configuration.md#task-configuration-task_config) for the full table of values.

---

### `load_prompt`

```python
def load_prompt(filename: str) -> str
```

Reads and returns the contents of a prompt file from the `prompts/` directory.

**Parameters**

| Name | Type | Description |
|---|---|---|
| `filename` | `str` | Filename (not full path) of the prompt file, e.g. `"docs.md"` |

**Returns** `str` — the UTF-8 decoded file contents.

**Raises** Calls `sys.exit(1)` with an error message if the file does not exist.

---

### `run_assistant`

```python
async def run_assistant(project_path: str, task: str, user_request: str) -> None
```

Core async function that configures and runs the Claude agent for a given task.

**Parameters**

| Name | Type | Description |
|---|---|---|
| `project_path` | `str` | Absolute or relative path to the target project directory |
| `task` | `str` | Task name — must be a key in `TASK_CONFIG` (`"docs"`, `"guide"`, or `"changelog"`) |
| `user_request` | `str` | The user-facing prompt sent to the agent; customises what gets generated |

**Behaviour**

1. Loads the system prompt from `prompts/<task_config.prompt_file>`.
2. Resolves and validates `project_path`.
3. Calls `claude_agent_sdk.query()` with `permission_mode="acceptEdits"` and `max_turns=60`.
4. Streams messages from the SDK:
   - `SystemMessage(subtype="init")` → prints the session ID.
   - `ResultMessage` → prints stop reason and optional summary.
5. All other message types are silently consumed (tool call progress is handled internally by the SDK).

**Example**

```python
import anyio
anyio.run(run_assistant, "/path/to/myproject", "docs", "Document the authentication module only")
```

---

### `main`

```python
def main() -> None
```

CLI entrypoint. Parses `sys.argv` using `argparse` and calls `anyio.run(run_assistant, ...)`.

**Arguments (CLI)**

| Argument | Required | Description |
|---|---|---|
| `task` | Yes | One of `docs`, `guide`, `changelog` |
| `project` | Yes | Path to the target project |
| `request` | No | Custom documentation request; falls back to `TASK_CONFIG[task]["default_request"]` |

```bash
python main.py docs /my/project
python main.py docs /my/project "Document only the API layer"
python main.py guide /my/project "Write a Docker deployment guide"
python main.py changelog /my/project
```

!!! note "Windows UTF-8 output"
    `main.py` automatically rewraps `sys.stdout` and `sys.stderr` in UTF-8 mode at import time on Windows systems whose terminal encoding is not already UTF-8. This prevents `UnicodeEncodeError` when the agent emits non-ASCII characters.

---

## `build_docs.py`

Prepares the MkDocs environment and builds the HTML site.

### `DEFAULT_MKDOCS_YML`

```python
DEFAULT_MKDOCS_YML: str
```

A format-string template for `mkdocs.yml`. Contains one placeholder: `{name}`, filled with the project directory name. Written by `ensure_mkdocs_config()` when no `mkdocs.yml` exists. Includes the Material theme with dark/light mode toggle, Mermaid support, and code copy buttons.

---

### `EXTRA_CSS`

```python
EXTRA_CSS: str
```

CSS string written to `docs/assets/extra.css` when that file does not exist. Provides:

- Screenshot border and drop-shadow styles (`.md-content img`)
- Screenshot placeholder dashed-box styles (`.screenshot-placeholder`)
- Tighter padding for API reference tables (`.md-typeset table`)

---

### `SCREENSHOTS_README`

```python
SCREENSHOTS_README: str
```

Markdown string written to `docs/assets/screenshots/README.md` explaining naming conventions (e.g. `home.png`, `login.png`) and recommended image format (PNG or WebP, ≥ 1280 × 720 px).

---

### `DOC_ASSISTANT_PAGE`

```python
DOC_ASSISTANT_PAGE: str
```

Markdown string for `docs/doc-assistant.md` — a managed page that explains how the documentation system works, how to run tasks manually, and how to add screenshots. Always overwritten by `ensure_doc_assistant_page()`.

---

### `ensure_mkdocs_config`

```python
def ensure_mkdocs_config(project: Path) -> None
```

Creates `mkdocs.yml` in the project root if it does not already exist. Uses the Material theme template with full navigation, dark/light mode toggle, Mermaid support, and code copy buttons.

**Parameters**

| Name | Type | Description |
|---|---|---|
| `project` | `Path` | Resolved project root path |

---

### `ensure_assets`

```python
def ensure_assets(project: Path) -> None
```

Ensures the `docs/assets/` tree exists:

- Creates `docs/assets/screenshots/` directory.
- Writes `docs/assets/extra.css` (screenshot borders, placeholder styles, tighter table spacing) if it does not exist.
- Writes `docs/assets/screenshots/README.md` (naming conventions guide) if it does not exist.

**Parameters**

| Name | Type | Description |
|---|---|---|
| `project` | `Path` | Resolved project root path |

---

### `ensure_doc_assistant_page`

```python
def ensure_doc_assistant_page(project: Path) -> None
```

Writes `docs/doc-assistant.md` — a managed page explaining the documentation system, manual run commands, and screenshot conventions. Always overwrites this file (it is fully managed by `build_docs.py`). Also appends a nav entry to `mkdocs.yml` if the page is not already listed.

**Parameters**

| Name | Type | Description |
|---|---|---|
| `project` | `Path` | Resolved project root path |

---

### `build`

```python
def build(project: Path) -> None
```

Orchestrates the full build sequence:

1. Checks that `docs/*.md` files exist; skips if none found.
2. Calls `ensure_mkdocs_config`, `ensure_assets`, `ensure_doc_assistant_page`.
3. Runs `mkdocs build --site-dir site` as a subprocess.
4. Prints the path to `site/index.html` on success, or the MkDocs error output on failure.

**Parameters**

| Name | Type | Description |
|---|---|---|
| `project` | `Path` | Resolved project root path |

**Raises** Calls `sys.exit(1)` if `mkdocs build` returns a non-zero exit code.

---

### `main` *(build_docs)*

```python
def main() -> None
```

CLI entrypoint. Accepts a single positional `project` argument and calls `build(Path(project).resolve())`.

```bash
python build_docs.py /path/to/project
```

---

## `install_hook.py`

Installs or removes the doc-assistant `pre-push` hook in a specific git repository.

### `HOOK_TEMPLATE`

```python
HOOK_TEMPLATE: str
```

A Bash script template (format string) written verbatim into `.git/hooks/pre-push`. It performs the following steps in a detached background subshell so the push is never blocked:

1. Sets `DOC_ASSISTANT_RUNNING=1` to prevent recursive hook calls.
2. Determines the project directory, remote, and branch via `git` commands.
3. Runs `main.py docs`, `main.py guide`, `main.py changelog`, and `build_docs.py` in sequence.
4. Stages generated output: `git add docs/ site/ CHANGELOG.md mkdocs.yml`.
5. If any files changed, commits with message `docs: auto-update YYYY-MM-DD` (`--no-verify`) and pushes to the same remote/branch (`--no-verify`).
6. All output is appended to `$PROJECT_DIR/.doc-assistant.log`.

The template contains one placeholder: `{doc_assistant_dir}`, which is substituted with the POSIX path to the doc-assistant installation directory.

---

### `to_bash_path`

```python
def to_bash_path(p: Path) -> str
```

Converts a Windows absolute path to a Git Bash–compatible POSIX path.

**Parameters**

| Name | Type | Description |
|---|---|---|
| `p` | `Path` | Any `pathlib.Path` |

**Returns** `str` — e.g. `C:\Users\matju\Projects` → `/c/Users/matju/Projects`.

**Example**

```python
from pathlib import Path
to_bash_path(Path("C:/Users/matju/Projects/doc-assistant"))
# "/c/Users/matju/Projects/doc-assistant"
```

---

### `main` *(install_hook)*

```python
def main() -> None
```

CLI entrypoint. Parses `project` (positional) and `--uninstall` (flag) from `sys.argv`.

- **Install**: substitutes `{doc_assistant_dir}` in `HOOK_TEMPLATE`, writes the result to `<project>/.git/hooks/pre-push`, and sets the executable bit (`chmod +x`).
- **Uninstall**: removes `<project>/.git/hooks/pre-push` if it exists.

On install, the hook will run all three doc tasks, build the HTML site, then auto-commit and auto-push the generated files in a detached background subshell. All output is written to `.doc-assistant.log`.

```bash
# Install
python install_hook.py /path/to/project

# Uninstall
python install_hook.py /path/to/project --uninstall
```

!!! note "No `--tasks` flag"
    The hook always runs all three tasks (`docs`, `guide`, `changelog`) and then `build_docs.py`. There is no CLI flag to select individual tasks — edit the installed hook script directly if you need to skip a task.

---

## `scan_and_install.py`

Batch hook installer and optional doc bootstrapper.

### `find_git_repos`

```python
def find_git_repos(root: Path, max_depth: int = 4) -> list[Path]
```

Recursively finds all git repository roots under `root`, pruning at `max_depth` directory levels to avoid scanning deeply nested `node_modules` or similar trees.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `root` | `Path` | — | Directory to scan |
| `max_depth` | `int` | `4` | Maximum depth relative to `root` |

**Returns** Sorted `list[Path]` of repository root directories.

---

### `hook_is_ours`

```python
def hook_is_ours(hook_path: Path) -> bool
```

Returns `True` if the file at `hook_path` exists and contains the string `"doc-assistant"`, indicating it was installed by this tool (rather than another hook manager).

**Parameters**

| Name | Type | Description |
|---|---|---|
| `hook_path` | `Path` | Path to a `pre-push` hook file |

---

### `install_hook` *(scanner)*

```python
def install_hook(repo: Path) -> bool
```

Installs the pre-push hook into `repo` by invoking `install_hook.py` as a subprocess.

**Returns** `True` if the subprocess exited with code 0.

---

### `generate_docs`

```python
def generate_docs(repo: Path) -> None
```

Runs all three doc tasks (`docs`, `guide`, `changelog`) followed by `build_docs.py` for the given repo, appending all output to `repo/.doc-assistant.log`.

**Parameters**

| Name | Type | Description |
|---|---|---|
| `repo` | `Path` | Resolved path to the git repository root |

---

### `main` *(scan_and_install)*

```python
def main() -> None
```

CLI entrypoint. Accepts `--root` and `--generate-docs` flags. Prints a summary table of hook installation status.

```bash
python scan_and_install.py --root C:/Users/matju/Projects --generate-docs
```

---

## `setup_global.py`

One-time global setup that makes doc-assistant fully automatic.

### `GLOBAL_HOOK`

```python
GLOBAL_HOOK: str
```

Bash script template written to `~/.git-hooks/pre-push` (the `core.hooksPath` location). This hook fires for **every** git repository on the machine. It includes an additional Projects-root filter — it checks that `PROJECT_DIR` starts with `~/Projects` and silently exits `0` for any repo outside that root, preventing doc generation on system or vendor repositories.

Contains two placeholders:

| Placeholder | Filled with |
|---|---|
| `{doc_assistant_dir}` | POSIX path to the doc-assistant installation |
| `{projects_root}` | POSIX path to `~/Projects` |

---

### `TEMPLATE_HOOK`

```python
TEMPLATE_HOOK: str
```

Bash script template written to `~/.git-templates/hooks/pre-push` (the `init.templateDir` location). Belt-and-suspenders fallback for repos created with `git init`. Identical to `GLOBAL_HOOK` except it omits the Projects-root filter.

Contains one placeholder: `{doc_assistant_dir}`.

---

### `STARTUP_VBS`

```python
STARTUP_VBS: str
```

VBScript string placed in the Windows Startup folder as `doc-assistant-scanner.vbs`. On every Windows login the script silently invokes `scan_and_install.py` via `WScript.Shell.Run` with window style `0` (hidden) so no console window appears.

Contains two placeholders:

| Placeholder | Filled with |
|---|---|
| `{scanner}` | Windows path to `scan_and_install.py` (backslashes doubled for VBScript) |
| `{projects_root}` | Windows path to `~/Projects` (backslashes doubled) |

---

### `to_bash_path` *(setup_global)*

Same signature and behaviour as the one in `install_hook.py` — converts Windows paths to Git Bash POSIX paths.

---

### `write_hook`

```python
def write_hook(path: Path, content: str) -> None
```

Writes `content` to `path` (creating parent directories as needed), then sets the executable bit.

---

### `git_config`

```python
def git_config(key: str, value: str) -> None
```

Runs `git config --global <key> <value>`. Prints a warning (but does not abort) if the command fails.

---

### `step_global_hook`

```python
def step_global_hook() -> None
```

Writes `~/.git-hooks/pre-push` using `GLOBAL_HOOK` and sets `git config --global core.hooksPath ~/.git-hooks`. This makes the hook fire for **every** git repository on the machine, not just individually configured ones.

---

### `step_template_dir`

```python
def step_template_dir() -> None
```

Writes `~/.git-templates/hooks/pre-push` using `TEMPLATE_HOOK` and sets `git config --global init.templateDir ~/.git-templates`. Serves as a fallback for repositories created with `git init`.

---

### `step_startup_scanner`

```python
def step_startup_scanner() -> None
```

Writes a VBScript file to the Windows Startup folder (`%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\doc-assistant-scanner.vbs`). The script silently launches `scan_and_install.py` on every login to pick up any newly cloned repos that the hook may have missed.

---

### `step_scan_existing`

```python
def step_scan_existing() -> None
```

Invokes `scan_and_install.py --root ~/Projects --generate-docs` as a subprocess, streaming output to the terminal.

---

### `step_self_document`

```python
def step_self_document() -> None
```

Generates documentation for the doc-assistant project itself (runs all three tasks and then `build_docs.py`), with output appended to `.doc-assistant.log`.

---

### `main` *(setup_global)*

```python
def main() -> None
```

Runs the five setup steps in order: `step_global_hook` → `step_template_dir` → `step_startup_scanner` → `step_scan_existing` → `step_self_document`. Prints a completion summary listing what each push will produce.

```bash
python setup_global.py
```
