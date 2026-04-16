# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased] - 2026-04-14

### Added

- **Core documentation engine** (`main.py`) — entry point that orchestrates all documentation generation tasks using the Claude API
- **Automated doc builder** (`build_docs.py`) — generates technical docs, user guides, changelogs, and full HTML sites from source code on demand
- **Global git pre-push hook installer** (`install_hook.py`) — installs a repository-level hook that triggers documentation generation automatically on every `git push`
- **Global setup utility** (`setup_global.py`) — configures doc-assistant as a global tool, enabling automatic documentation across all local repositories
- **Repository scanner** (`scan_and_install.py`) — scans local git repositories and installs the pre-push hook in bulk
- **Prompt templates** for each generation task:
  - `prompts/docs.md` — system prompt for technical API/reference documentation
  - `prompts/guides.md` — system prompt for user-facing getting-started and usage guides
  - `prompts/changelog.md` — system prompt for Keep a Changelog-format release notes
- **MkDocs site** (`mkdocs.yml` + `docs/`) — full documentation site with custom CSS, covering:
  - Getting started guide (`docs/guides/getting-started.md`)
  - Usage guide (`docs/guides/usage.md`)
  - Troubleshooting guide (`docs/guides/troubleshooting.md`)
  - API reference (`docs/api/index.md`)
  - Architecture overview (`docs/architecture.md`)
  - Configuration reference (`docs/configuration.md`)
  - Tool overview page (`docs/doc-assistant.md`)
- **`requirements.txt`** — pinned Python dependencies for reproducible installs
- **`README.md`** — project overview, quick-start instructions, and feature summary
- **`.gitignore`** — standard Python/MkDocs ignore rules

[Unreleased]: https://github.com/fitum/doc-assistant/commits/HEAD
