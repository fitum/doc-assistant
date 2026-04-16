# Configuration

doc-assistant has no configuration file of its own — all behaviour is controlled through CLI arguments, the `TASK_CONFIG` dictionary in `main.py`, and the prompt files in `prompts/`.

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | **Yes** | API key for the Anthropic Claude API. Passed through to the Claude Agent SDK automatically. |
| `DOC_ASSISTANT_RUNNING` | Internal | Set to `1` by the hook before any generation begins. Prevents recursive hook calls when the auto-push fires. Never set manually. |
| `PYTHONIOENCODING` | Internal | Set to `utf-8` by the hook. Prevents `UnicodeEncodeError` on Windows terminals using code pages other than UTF-8. |

```bash
# Linux / macOS
export ANTHROPIC_API_KEY="sk-ant-api03-..."

# Windows PowerShell
$Env:ANTHROPIC_API_KEY = "sk-ant-api03-..."

# Windows CMD
set ANTHROPIC_API_KEY=sk-ant-api03-...
```

## Task Configuration (`TASK_CONFIG`)

Defined in `main.py`. Each entry controls one task mode.

| Key | Type | Description |
|---|---|---|
| `prompt_file` | `str` | Filename inside `prompts/` to use as the Claude system prompt |
| `tools` | `list[str]` | SDK tool names the agent is allowed to invoke |
| `description` | `str` | Human-readable label printed during execution |
| `default_request` | `str` | Fallback user message when no `request` argument is given on the CLI |

### Default values

| Task | `prompt_file` | `tools` | Default request |
|---|---|---|---|
| `docs` | `docs.md` | Read, Write, Glob, Grep, Bash | Explore the project structure and generate comprehensive technical documentation. Include module overviews, API references, and create or update the README. |
| `guide` | `guides.md` | Read, Write, Glob, Grep, Bash | Explore the project and create a clear getting-started guide covering installation, configuration, and basic usage with examples. |
| `changelog` | `changelog.md` | Read, Write, Bash | Analyze the git history and generate a CHANGELOG.md following the Keep a Changelog format, grouping changes by version with Added, Changed, Fixed, and Removed categories. |

## Agent Options (`ClaudeAgentOptions`)

Passed to `claude_agent_sdk.query()` inside `run_assistant()`.

| Option | Value | Description |
|---|---|---|
| `cwd` | resolved project path | Working directory for all tool calls; scopes the agent to the target project |
| `allowed_tools` | from `TASK_CONFIG` | Restricts which tools the agent may invoke |
| `permission_mode` | `"acceptEdits"` | Automatically accepts file writes — required for non-interactive hook execution |
| `system_prompt` | loaded from `prompts/` | Task-specific instruction set for the Claude model |
| `max_turns` | `60` | Maximum agent turns before forceful stop |

To raise the turn limit for very large projects, edit `main.py`:

```python
ClaudeAgentOptions(
    ...
    max_turns=120,   # increase as needed
)
```

## Scan & Install Options (`scan_and_install.py`)

| CLI flag | Type | Default | Description |
|---|---|---|---|
| `--root` | `Path` | `~/Projects` | Root directory to recursively scan for git repositories |
| `--generate-docs` | flag | `False` | Also run the full doc suite on repos that have no `docs/` or `CHANGELOG.md` yet |

```bash
# Scan default root, install hooks only
python scan_and_install.py

# Scan a custom root and generate missing docs
python scan_and_install.py --root D:/work --generate-docs
```

## Hook Installer Options (`install_hook.py`)

| CLI argument | Description |
|---|---|
| `project` (positional) | Path to the git repository where the hook will be installed |
| `--uninstall` | Remove the doc-assistant hook from the repository |

```bash
# Install
python install_hook.py C:/Users/matju/Projects/MyApp

# Uninstall
python install_hook.py C:/Users/matju/Projects/MyApp --uninstall
```

## Build Options (`build_docs.py`)

| CLI argument | Description |
|---|---|
| `project` (positional) | Path to the project root containing `docs/` and (optionally) `mkdocs.yml` |

```bash
python build_docs.py /path/to/project
```

If `mkdocs.yml` does not exist, `build_docs.py` creates a default one using the Material theme with sensible defaults.  
If `docs/assets/extra.css` does not exist, it is created with screenshot and table styles.

## Prompt Files (`prompts/`)

The prompt files are plain Markdown. Edit them to change what the Claude agent produces.

| File | Purpose |
|---|---|
| `prompts/docs.md` | System prompt for the `docs` task — controls output structure, content requirements, and writing standards |
| `prompts/guides.md` | System prompt for the `guide` task — controls guide structure and writing principles |
| `prompts/changelog.md` | System prompt for the `changelog` task — controls categorization rules and output format |

## Example: Complete `mkdocs.yml` (auto-generated)

When `build_docs.py` creates `mkdocs.yml` from scratch, it produces:

```yaml
site_name: my-project
docs_dir: docs
site_dir: site

theme:
  name: material
  palette:
    - scheme: default
      primary: indigo
      accent: indigo
      toggle:
        icon: material/brightness-7
        name: Switch to dark mode
    - scheme: slate
      primary: indigo
      accent: indigo
      toggle:
        icon: material/brightness-4
        name: Switch to light mode
  features:
    - navigation.tabs
    - navigation.sections
    - navigation.expand
    - navigation.top
    - navigation.indexes
    - search.highlight
    - search.share
    - content.code.copy
    - content.tabs.link

markdown_extensions:
  - admonition
  - pymdownx.details
  - pymdownx.superfences:
      custom_fences:
        - name: mermaid
          class: mermaid
          format: !!python/name:pymdownx.superfences.fence_code_format
  - pymdownx.tabbed:
      alternate_style: true
  - pymdownx.highlight:
      anchor_linenums: true
  - pymdownx.inlinehilite
  - toc:
      permalink: true
  - attr_list
  - md_in_html
  - tables

extra_css:
  - assets/extra.css

extra_javascript:
  - https://unpkg.com/mermaid@10/dist/mermaid.min.js
```

## Global Setup Configuration (`setup_global.py`)

`setup_global.py` writes two hook variants and one global git config change. No CLI flags are available — it always performs all five steps.

| git config key | Value | Effect |
|---|---|---|
| `core.hooksPath` | `~/.git-hooks` | All git operations (push, commit) in any repo use this hook directory |
| `init.templateDir` | `~/.git-templates` | All repos created with `git init` copy hooks from this template |

The Projects-root filter in `~/.git-hooks/pre-push` restricts generation to repos located under `~/Projects`. Repos outside that path are silently skipped.
