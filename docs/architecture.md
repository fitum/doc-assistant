# Architecture

## System Overview

doc-assistant is a thin orchestration layer around the **Claude Agent SDK**. Each documentation task is modelled as a stateless subprocess: it receives a project path, loads a task-specific system prompt, and streams the Claude agent's tool calls and results until the task is complete. The agent is given a restricted set of tools (`Read`, `Write`, `Glob`, `Grep`, `Bash`) so it can explore and modify the target project's filesystem without touching anything outside it.

```mermaid
graph TD
    subgraph "User triggers"
        A1[git push] -->|pre-push hook| HOOK
        A2[manual CLI] --> CLI
    end

    subgraph "doc-assistant"
        HOOK["pre-push Bash hook\n(.git/hooks/pre-push)"] --> CLI
        CLI["main.py\nargparse CLI"]
        CLI --> RUN["run_assistant()"]
        RUN --> SDK["claude_agent_sdk.query()"]
        PROMPTS["prompts/\ndocs.md · guides.md · changelog.md"] --> RUN
    end

    subgraph "Claude (Anthropic API)"
        SDK <-->|streaming messages| CLAUDE["Claude model"]
        CLAUDE -->|tool calls| TOOLS
        TOOLS["Read · Write · Glob · Grep · Bash"]
    end

    subgraph "Target project filesystem"
        TOOLS --> FS["docs/\nmkdocs.yml\nCHANGELOG.md\nREADME.md"]
    end

    subgraph "Build step"
        BUILD["build_docs.py"]
        FS --> BUILD
        BUILD --> SITE["site/\nindex.html"]
    end
```

## Components

| Component | File | Responsibility |
|---|---|---|
| **CLI entrypoint** | `main.py` | Parses arguments, loads the system prompt, calls `run_assistant()` |
| **Agent runner** | `run_assistant()` in `main.py` | Configures `ClaudeAgentOptions`, streams SDK messages, prints progress |
| **System prompts** | `prompts/docs.md`, `prompts/guides.md`, `prompts/changelog.md` | Instruct the Claude agent on what to produce and how to structure it |
| **Hook installer** | `install_hook.py` | Writes a Bash `pre-push` hook into a specific repo's `.git/hooks/` |
| **Global setup** | `setup_global.py` | Configures `core.hooksPath`, `init.templateDir`, Windows Startup entry, and bootstraps existing repos |
| **Repo scanner** | `scan_and_install.py` | Walks a directory tree, finds git repos, installs hooks, optionally generates docs |
| **HTML builder** | `build_docs.py` | Ensures `mkdocs.yml` and asset files exist, then calls `mkdocs build` |

## Data Flow

### Manual run (single task)

```
User
 └─ python main.py docs /my/project "Optional custom request"
      └─ load prompts/docs.md (system prompt)
      └─ anyio.run(run_assistant, ...)
           └─ claude_agent_sdk.query(prompt, options)
                └─ Claude agent ← → target project filesystem
                └─ ResultMessage → print summary to stdout
```

### Automatic run (git push)

```
git push
 └─ .git/hooks/pre-push  (or ~/.git-hooks/pre-push for global hook)
      └─ (background subshell)
           ├─ python main.py docs      $PROJECT_DIR
           ├─ python main.py guide     $PROJECT_DIR
           ├─ python main.py changelog $PROJECT_DIR
           └─ python build_docs.py     $PROJECT_DIR
      └─ log → $PROJECT_DIR/.doc-assistant.log
```

The hook exits `0` immediately so the push is never blocked.

### Global setup flow

```
python setup_global.py
 ├─ Write ~/.git-hooks/pre-push          (core.hooksPath)
 ├─ Write ~/.git-templates/hooks/pre-push (init.templateDir)
 ├─ Write Windows Startup .vbs           (silent login scanner)
 └─ python scan_and_install.py --root ~/Projects --generate-docs
      └─ rglob(".git") → install hooks → optional doc generation
```

## Key Technical Decisions

| Decision | Rationale |
|---|---|
| **Background hook execution** | Wrapping the doc-generation pipeline in a detached subshell (`... & `) ensures `git push` always returns immediately regardless of how long generation takes. |
| **Per-task system prompts** | Keeping docs, guides, and changelog prompts in separate files makes each task independently tuneable without touching code. |
| **`permission_mode="acceptEdits"`** | The SDK is allowed to write files without interactive confirmation — required for non-interactive hook execution. |
| **`max_turns=60`** | Generous turn budget for large projects; can be raised in `TASK_CONFIG` if a project has many modules. |
| **Windows path conversion** | `to_bash_path()` converts `C:\Users\...` to `/c/Users/...` so Git Bash hook scripts receive valid POSIX paths on Windows. |
| **VBScript startup launcher** | A `.vbs` file in the Windows Startup folder runs the scanner without showing a console window — equivalent to a cron job for Windows. |
