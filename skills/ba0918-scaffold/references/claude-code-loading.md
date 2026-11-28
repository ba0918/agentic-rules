# Claude Code: when the router loads

Facts about one tool, as its official documentation stated them on 2026-11-28. They change with
its releases, so a detail here may be stale for a later version.

- Native `AGENTS.md` support starts at v2.1.277.
- By default, any of `CLAUDE.md`, `.claude/CLAUDE.md` and `CLAUDE.local.md` suppresses the
  `AGENTS.md` fallback, including files outside the repository — in the working directory or
  any ancestor.
- User-scope and managed `CLAUDE.md` files and `.claude/rules/` do not suppress it.
- The Project instructions setting changes this: `claude-md-and-agents-md` loads both,
  `claude-md` needs an import to reach the router, and `managed-only` does not load the project
  router at startup.
- A prose mention of `AGENTS.md` is not an import. Resolve import paths relative to the
  importing file and check that they reach the router.
- For older Claude Code or sessions without native support, users must manually create a
  `CLAUDE.md` beside `AGENTS.md` containing `@AGENTS.md`, including on new setups. An existing
  working import can stay.
