@AGENTS.md

## Claude Code notes
- Codex (GPT-6.3 Astra) leads the CAD work since 2026-12-11; don't edit the same files while a Codex run is working on them.
- Project skills in `.claude/skills/`: `verify`, `fusion-change`, `codex-fusion`, `repo-upkeep` (the daily scheduled upkeep). `verify` and `fusion-change` have Codex copies in `.agents/skills/`: change both.
- Docs MCP servers: `claude-code-docs`, `claude-platform-docs`, `openai-docs`. Check features there, not from memory.
- Bash: use absolute paths instead of a leading `cd`; wait on long jobs with `run_in_background` or Monitor, never `sleep`.
