# API Reference

This page documents every public function and module in doc-assistant.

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

---

## `build_docs.py`

Prepares the MkDocs environment and builds the HTML site.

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

- **Install**: writes `HOOK_TEMPLATE` to `<project>/.git/hooks/pre-push` and sets the execute bit.
- **Uninstall**: removes `<project>/.git/hooks/pre-push` if it exists.

The hook runs all three doc tasks plus the HTML build in a detached background subshell, writing output to `$PROJECT_DIR/.doc-assistant.log`.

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

Writes `~/.git-hooks/pre-push` and sets `git config --global core.hooksPath ~/.git-hooks`. This makes the hook fire for **every** git repository on the machine, not just individually configured ones.

---

### `step_template_dir`

```python
def step_template_dir() -> None
```

Writes `~/.git-templates/hooks/pre-push` and sets `git config --global init.templateDir ~/.git-templates`. Serves as a fallback for repositories created with `git init`.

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

Generates documentation for the doc-assistant project itself and builds the HTML site, with output appended to `.doc-assistant.log`.

---

### `main` *(setup_global)*

```python
def main() -> None
```

Runs the five setup steps in order: `step_global_hook` → `step_template_dir` → `step_startup_scanner` → `step_scan_existing` → `step_self_document`. Prints a completion summary listing what each push will produce.

```bash
python setup_global.py
```
