# Troubleshooting

This page lists the most common errors encountered when running doc-assistant, along with their causes and fixes.

---

## API key errors

### `AuthenticationError` or `ANTHROPIC_API_KEY not set`

**Symptom:** The run fails immediately with an authentication error or a message about a missing API key.

**Cause:** The `ANTHROPIC_API_KEY` environment variable is not set in the current shell session.

**Fix:**

=== "Linux / macOS"
    ```bash
    export ANTHROPIC_API_KEY="sk-ant-api03-..."
    ```

=== "Windows PowerShell"
    ```powershell
    $Env:ANTHROPIC_API_KEY = "sk-ant-api03-..."
    ```

=== "Windows CMD"
    ```cmd
    set ANTHROPIC_API_KEY=sk-ant-api03-...
    ```

Verify the variable is visible to the process:

```bash
echo $ANTHROPIC_API_KEY          # Linux / macOS / Git Bash
echo $Env:ANTHROPIC_API_KEY      # PowerShell
```

To make it permanent, add the `export` line to `~/.bashrc` (Linux/macOS) or your PowerShell `$PROFILE`.

---

## Missing Python packages

### `ModuleNotFoundError: No module named 'claude_agent_sdk'`

**Cause:** The Python dependencies were not installed, or the wrong Python / virtual environment is active.

**Fix:**

```bash
pip install -r requirements.txt
```

If you use a virtual environment, activate it first:

```bash
source .venv/bin/activate        # Linux / macOS / Git Bash
.venv\Scripts\Activate.ps1       # PowerShell
```

Then confirm the packages are present:

```bash
pip show claude-agent-sdk anyio mkdocs mkdocs-material pymdown-extensions
```

---

## `main.py` errors

### `Error: project path does not exist: ...`

**Cause:** The path you passed as the second argument does not exist or was mistyped.

**Fix:** Use an absolute path, or `cd` into the target directory and use `.`:

```bash
python main.py docs .
python main.py docs /absolute/path/to/project
```

### `Error: prompt file not found: prompts/docs.md`

**Cause:** `main.py` is being run from a directory other than the doc-assistant project root, so it cannot find the `prompts/` folder.

**Fix:** Always run `main.py` from the doc-assistant project root, or use the full path:

```bash
cd /path/to/doc-assistant
python main.py docs /path/to/target-project
```

---

## Agent stops early

### `Done. Stop reason: max_turns`

**Cause:** The agent used all 60 allowed turns before finishing. This happens with very large projects.

**Fix:** Raise `max_turns` in `main.py`:

```python
ClaudeAgentOptions(
    cwd=str(project),
    allowed_tools=config["tools"],
    permission_mode="acceptEdits",
    system_prompt=system_prompt,
    max_turns=120,   # ← increase as needed
)
```

Alternatively, break the project into scoped custom requests:

```bash
python main.py docs /path/to/project "Document only the src/api/ module"
python main.py docs /path/to/project "Document only the src/auth/ module"
```

---

## `mkdocs build` failures

### `[build_docs] mkdocs build failed`

**Cause:** MkDocs is not installed, or a Markdown file references a `nav:` entry that does not exist.

**Fix — missing MkDocs:**

```bash
pip install mkdocs mkdocs-material pymdown-extensions
```

**Fix — broken nav entry:**

Open `mkdocs.yml` and check that every file listed under `nav:` actually exists in `docs/`. Remove or correct any entries pointing to missing files.

### `Config file 'mkdocs.yml' does not exist`

**Cause:** `mkdocs serve` or a raw `mkdocs build` was run from a directory that has no `mkdocs.yml`.

**Fix:** Either run `build_docs.py` first (it creates `mkdocs.yml` automatically), or `cd` to the project root before running MkDocs commands.

---

## Git hook not firing

### Push completes silently — no `[doc-assistant]` messages

**Cause 1:** The hook is not installed.

**Check:**
```bash
cat /path/to/project/.git/hooks/pre-push
```

If the file is missing or does not contain `# doc-assistant pre-push hook`, install it:

```bash
python install_hook.py /path/to/project
```

**Cause 2 (global hook):** `core.hooksPath` points to a different directory than where the hook was written.

**Check:**
```bash
git config --global core.hooksPath
ls ~/.git-hooks/
```

**Fix:** Re-run `setup_global.py` to regenerate the hook in the correct location.

**Cause 3:** The repository is outside `~/Projects`. The global hook skips repos that are not under the Projects root. Use `install_hook.py` for per-repo installation instead.

---

## Background tasks fail silently

### The push message appears but no documentation is generated

**Check the log file:**

```bash
tail -100 /path/to/project/.doc-assistant.log
```

Common causes found in the log:

| Log message | Fix |
|---|---|
| `ANTHROPIC_API_KEY not set` | Set the env var in your shell profile so it is available to background processes |
| `ModuleNotFoundError` | The background process uses a different Python; specify the full path to your venv's `python` in the hook script |
| `python: command not found` | Use `python3` instead, or add Python to `PATH` permanently |

### Pointing the hook to a virtual environment's Python

Edit the installed hook at `/path/to/project/.git/hooks/pre-push` and replace `python` with the full path to your venv Python:

```bash
# Before
python "$DOC_ASSISTANT_DIR/main.py" docs "$PROJECT_DIR"

# After
/c/Users/you/Projects/doc-assistant/.venv/Scripts/python "$DOC_ASSISTANT_DIR/main.py" docs "$PROJECT_DIR"
```

---

## Windows-specific issues

### `UnicodeEncodeError` in the terminal

**Cause:** Windows CMD and older PowerShell sessions default to a code page that cannot display UTF-8 characters.

**Fix:** `main.py` automatically rewraps stdout and stderr in UTF-8 mode on Windows. If you still see errors, run:

```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
chcp 65001
```

### Paths with spaces

If your project path contains spaces, always quote it:

```bash
python main.py docs "C:/Users/you/My Projects/MyApp"
python install_hook.py "C:/Users/you/My Projects/MyApp"
```

### `python: command not found` in Git Bash

**Cause:** Git Bash on Windows may not have `python` on `PATH`.

**Fix:** Use `python3`, or open a Git Bash session with your venv activated:

```bash
source /c/Users/you/Projects/doc-assistant/.venv/Scripts/activate
```

---

## `scan_and_install.py` issues

### `Scan root not found: C:/Users/you/Projects`

**Cause:** The `~/Projects` directory does not exist (common on non-Windows systems or fresh Windows installs).

**Fix:** Create the directory or pass a custom root:

```bash
mkdir -p ~/Projects
python scan_and_install.py

# — or —
python scan_and_install.py --root /path/to/your/repos
```

### `Error: '...' is not a git repository`

**Cause:** `install_hook.py` was run against a directory that has no `.git/` folder.

**Fix:** Ensure the path is a git repository root:

```bash
ls /path/to/project/.git    # must exist
```

---

## Auto-commit push failures

### `[doc-assistant] Docs committed and pushed` never appears in the log

**Cause 1:** The auto-push was rejected by a branch protection rule (common on `main` / `master` in GitHub/GitLab with PR-required policies).

**Fix:** Edit the installed hook at `.git/hooks/pre-push` and remove the auto-push lines (keep the `git add` and `git commit` lines if you still want auto-commits):

```bash
# Remove or comment out this line:
git push "$REMOTE" "$BRANCH" --no-verify >> "$LOG_FILE" 2>&1 && \
```

**Cause 2:** There were no doc changes, so git skipped the commit.

**Check:** Look for `[doc-assistant] No doc changes to commit.` in the log — this is normal behaviour, not an error.

**Cause 3:** The auto-push triggered the hook again infinitely (shouldn't happen, but possible if `DOC_ASSISTANT_RUNNING` was not exported).

**Fix:** Re-install the hook to get the latest template which includes the guard:

```bash
python install_hook.py /path/to/project --uninstall
python install_hook.py /path/to/project
```

---

## Still stuck?

1. Check `.doc-assistant.log` — it captures the full output of every background run.
2. Run the failing command manually (not via hook) so you see output directly in your terminal.
3. Confirm `ANTHROPIC_API_KEY` is set in the same shell you're running from.
4. Check the [API Reference](../api/index.md) for the exact function signatures and option defaults.
