# Usage

This guide covers day-to-day workflows: running individual tasks, writing custom requests, monitoring progress, previewing the site, and batch-processing multiple repositories.

---

## Task modes

doc-assistant has three task modes, each producing a different type of output:

| Command | Output | Default target |
|---|---|---|
| `python main.py docs <project>` | `docs/` tree + `mkdocs.yml` | Technical documentation — architecture, API reference, configuration |
| `python main.py guide <project>` | `docs/guides/` tree | User-facing guides — getting started, usage, deployment |
| `python main.py changelog <project>` | `CHANGELOG.md` | Version history derived from git commit messages |

Run all three in sequence to generate a complete documentation set:

```bash
python main.py docs      /path/to/project
python main.py guide     /path/to/project
python main.py changelog /path/to/project
python build_docs.py     /path/to/project
```

---

## Writing custom requests

Each command accepts an optional third argument that tells the Claude agent exactly what to focus on. Without it, a sensible default request is used.

```bash
# Default (no custom request)
python main.py docs /path/to/project

# Focused on a module
python main.py docs /path/to/project "Document only the authentication module"

# Focused on an audience
python main.py guide /path/to/project "Write a deployment guide for Linux production servers"

# Limited git range
python main.py changelog /path/to/project "Generate changelog for the last 10 commits only"

# Architecture-specific
python main.py docs /path/to/project "Produce an architecture overview with a Mermaid sequence diagram for the login flow"
```

!!! tip
    Custom requests are passed verbatim as the user turn to the Claude agent. Be as specific as you like — the agent will follow the instruction while respecting the system prompt's output structure.

---

## Understanding the output

Every run prints the same pattern:

```
Generating technical documentation for: C:/Users/you/Projects/MyApp
Task: Explore the project structure and generate...

------------------------------------------------------------
Session: sess_01AbCdEf...        ← unique session ID for this run

------------------------------------------------------------

Done. Stop reason: end_turn      ← agent finished normally

Summary:
Files written:
  - docs/index.md
  - docs/architecture.md
  ...
```

| Field | Meaning |
|---|---|
| **Session** | Anthropic session ID; useful for debugging or support tickets |
| **Stop reason: end_turn** | Agent completed normally |
| **Stop reason: max_turns** | Agent hit the 60-turn limit; output may be incomplete (see [Troubleshooting](troubleshooting.md#agent-stops-early)) |
| **Summary** | Agent's own summary of what it wrote |

---

## Building and previewing the documentation site

### One-time build

```bash
python build_docs.py /path/to/project
```

Produces a `site/` directory. Open `site/index.html` in any browser.

### Live preview with hot reload

Useful while editing Markdown files manually:

```bash
cd /path/to/project
mkdocs serve
```

Browse to `http://127.0.0.1:8000`. The page refreshes automatically on every file save.

### What `build_docs.py` does automatically

If these files do not exist, `build_docs.py` creates them so MkDocs can always build successfully:

| File | Action |
|---|---|
| `mkdocs.yml` | Created with Material theme, dark/light toggle, Mermaid support |
| `docs/assets/extra.css` | Screenshot border and placeholder styles |
| `docs/assets/screenshots/README.md` | Naming conventions for screenshot files |
| `docs/doc-assistant.md` | Managed page explaining the documentation system |

---

## Auto-commit and auto-push

When triggered by the git hook, doc-assistant does more than just generate files — it also commits the result and pushes it back to the remote automatically. After the HTML build succeeds, the hook runs:

```bash
git add docs/ site/ CHANGELOG.md mkdocs.yml
git commit --no-verify -m "docs: auto-update YYYY-MM-DD"
git push <remote> <branch> --no-verify
```

This keeps documentation permanently in the repository without any manual `git add` / `git commit` steps. The final lines in `.doc-assistant.log` will confirm:

```
[doc-assistant] Docs committed and pushed to origin/main
```

Or, if nothing changed since last time:

```
[doc-assistant] No doc changes to commit.
```

**Recursive-push guard** — the hook exports `DOC_ASSISTANT_RUNNING=1` before doing anything. When the auto-push fires a new `pre-push` event, the hook detects this variable and exits `0` immediately, preventing an infinite loop.

!!! warning "Force-push and protected branches"
    The auto-push uses `--no-verify` but not `--force`. If your branch has push protection rules (e.g., requires a PR), the auto-commit push will fail silently. Check `.doc-assistant.log` for the error. In that case, remove the auto-push lines from the hook script and commit the docs manually after generation.

---

## Monitoring background runs

When the git hook triggers a push, all tasks run in the background. Follow progress in real time:

```bash
tail -f /path/to/project/.doc-assistant.log
```

The log file captures stdout and stderr from every task. A complete run ends with:

```
[build_docs] Done. Open: file:///C:/Users/you/Projects/MyApp/site/index.html
[doc-assistant] Docs committed and pushed to origin/main
```

---

## Managing the git hook

### Install on a single repository

```bash
python install_hook.py /path/to/project
```

### Uninstall from a single repository

```bash
python install_hook.py /path/to/project --uninstall
```

### Check whether the hook is installed

```bash
cat /path/to/project/.git/hooks/pre-push
```

A doc-assistant hook contains the comment `# doc-assistant pre-push hook`.

---

## Batch operations across multiple repositories

`scan_and_install.py` scans a directory tree, installs hooks on every git repo found, and optionally generates initial documentation.

### Install hooks only

```bash
python scan_and_install.py
# Scans ~/Projects by default
```

### Install hooks and generate docs for repos with none yet

```bash
python scan_and_install.py --generate-docs
```

### Scan a custom root directory

```bash
python scan_and_install.py --root D:/work --generate-docs
```

**Expected output:**

```
Found 12 git repo(s) under C:/Users/you/Projects

  Installing hook in ProjectA...
  Installing hook in ProjectB...

Hook status:
  Already installed : 9
  Newly installed   : 2
  Failed            : 1
    - C:/Users/you/Projects/ProjectC

Generating docs for 3 repo(s) with no documentation yet:
  Generating docs for ProjectA  (log: .doc-assistant.log)
  Generating docs for ProjectB  (log: .doc-assistant.log)

Done.
```

!!! warning
    `--generate-docs` runs all three tasks sequentially for each undocumented repo. For many large repos this can take several minutes. Run it overnight or during a break.

---

## Adding screenshots

Place PNG or WebP screenshots in `docs/assets/screenshots/` and embed them in any Markdown page:

```markdown
![Login screen](../assets/screenshots/login.png)
```

Where no screenshot exists yet, insert a placeholder so reviewers know one is needed:

```html
<div class="screenshot-placeholder">
  📷 Screenshot: [describe what the user should see here]
</div>
```

The placeholder renders as a styled dashed box in the built site.

---

## Customising what the agent produces

All agent behaviour is controlled by the prompt files in `prompts/`. Edit them to change output structure, writing style, or content requirements without touching any Python code.

| File | Controls |
|---|---|
| `prompts/docs.md` | Technical docs structure, section requirements, diagram rules |
| `prompts/guides.md` | Guide structure, writing principles, screenshot rules |
| `prompts/changelog.md` | Changelog categories, format, git range rules |

After editing a prompt, re-run the relevant task to regenerate the output with the new instructions.

---

## Working with doc-assistant programmatically

You can call `run_assistant` from your own Python scripts:

```python
import anyio
from pathlib import Path

# Import directly from main.py (adjust path as needed)
import sys
sys.path.insert(0, "/path/to/doc-assistant")
from main import run_assistant

# Generate docs for a project
anyio.run(
    run_assistant,
    "/path/to/my-project",   # project_path
    "docs",                  # task: "docs" | "guide" | "changelog"
    "Document only the REST API layer",  # custom request
)
```
