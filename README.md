# MCP Server for Database Querying

Read-only MCP server (Python, official MCP SDK `FastMCP`, SQLAlchemy 2, PyMySQL) over a fictional MySQL database `company_analytics`.
Open `website/index.html` in a browser for the learning site.

## Setup (macOS, from the project root)
```bash
python3 --version                      # need 3.10+
python3 -m venv .venv && source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r backend/requirements.txt
cp .env.example .env                   # then edit DB_PASSWORD
mysql -u root -p < database/schema.sql
mysql -u root -p < database/seed.sql
mysql -u root -p < database/create_readonly_user.sql
cd backend && pytest -q                # tests need no database
python -m app.server                   # stdio server; waits for an MCP client
```
`mysql` must be installed (e.g. `brew install mysql && brew services start mysql`).
Test interactively: `npx @modelcontextprotocol/inspector python -m app.server` (from `backend/`).

## Claude Desktop config (check your client's docs for the current format)
```json
{"mcpServers":{"company-analytics-db":{
  "command":"/ABS/PATH/mcp-database-query-server/.venv/bin/python",
  "args":["-m","app.server"],
  "env":{"PYTHONPATH":"/ABS/PATH/mcp-database-query-server/backend"}}}}
```
Credentials are read from the project `.env`, not from the client config.

## Security notes
SELECT-only MySQL user (main boundary); sqlglot parse-based validation (one SELECT, approved tables, no INTO/locks/variables, blocked functions);
bound parameters; row cap, response cap, `MAX_EXECUTION_TIME`; safe errors; logs hold tool name, duration, status only.
Limitations: parser/MySQL differences, UNION rejected, costly valid queries still possible.

## Status
Not yet verified end-to-end: dependency versions, live MySQL, MCP client connection. See the website's Troubleshooting section.

## More
- Full prerequisites and a step-by-step guide: `PREREQUISITES.md`
- Download everything as a zip: `python3 website/build_zip.py` (creates `website/downloads/`)
