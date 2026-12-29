# Claude Code, Cursor & MCP Starter Pack (Free MIT Lite)

Free MIT-licensed starter sample extracted from the **Claude Code, Cursor & MCP Production Kit (2026)**:

- **3 real `CLAUDE.md` blueprints**: Next.js 15 App Router, FastAPI + SQLAlchemy 2, SQLite / Cloudflare D1 migrations.
- **5 real Cursor `.mdc` rules**: async params, strict TS null safety, SQL leftmost-prefix indexing, secrets guard, and MCP least privilege.
- **Read-only Python OpenAPI → FastMCP CLI** (`openapi_to_mcp_lite.py`, stdlib-only, GET endpoints) + sample OpenAPI 3.1 fixture + passing `unittest` suite.

## Run the Converter Test

```bash
python3 -m unittest openapi-to-mcp-lite/tests/test_lite.py -v
```

## Live Remote MCP Server & Web Audit Desk

Run live SPF/DMARC, technical SEO, and Shopify CRO checks in Claude Code or Cursor with zero local setup:

- **Free Remote MCP Server (no API key)**: https://mcp.windtask.com/ (`https://mcp.windtask.com/mcp`)
- **Automated SaaS Audit & Teardown Desk (TeardownDesk)**: https://audit.windtask.com/?utm_source=github&utm_medium=readme&utm_campaign=claude_cursor_mcp_kit_lite

## License

MIT
