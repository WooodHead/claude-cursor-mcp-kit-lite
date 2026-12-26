# Claude Code, Cursor & MCP Starter Pack (Free MIT Lite)

Free MIT-licensed starter sample extracted from the **Claude Code, Cursor & MCP Production Kit (2026)**:

- **3 real `CLAUDE.md` blueprints**: Next.js 15 App Router, FastAPI + SQLAlchemy 2, SQLite / Cloudflare D1 migrations.
- **5 real Cursor `.mdc` rules**: async params, strict TS null safety, SQL leftmost-prefix indexing, secrets guard, and MCP least privilege.
- **Read-only Python OpenAPI → FastMCP CLI** (`openapi_to_mcp_lite.py`, stdlib-only, GET endpoints) + sample OpenAPI 3.1 fixture + passing `unittest` suite.

## Run the Converter Test

```bash
python3 -m unittest openapi-to-mcp-lite/tests/test_lite.py -v
```

## Lite vs. Complete 2026 Production Kit

| Component | Free MIT Lite (this repo) | Full Production Kit ($21.75 launch) |
| --- | :---: | :---: |
| `CLAUDE.md` stack blueprints | 3 | **24** |
| Scoped Cursor `.mdc` rules | 5 | **55** |
| OpenAPI → MCP CLI | Python GET-only | **Python + TypeScript (full + `--read-only`)** |
| 5-Client MCP configs + token CSV | — | **8 files** (Claude Desktop/Code, Cursor, VS Code, Codex) |
| Production release & rollback checklists | — | **15 checklists** |
| Offline searchable HTML browser | — | **Included** (instant search + 1-click copy) |
| Commercial license & instant ZIP | MIT sample | **Personal & team commercial license** |

**[Get the complete 110-file ZIP ($29 → $21.75 with code `WELCOME25` auto-applied)](https://windseed.app/claude-mcp-kit)**

No account signup required · Instant Dodo Payments ZIP download · 14-day refund guarantee.
