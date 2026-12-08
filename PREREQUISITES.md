# Prerequisites and Run Guide (macOS)

Everything you need to know and install to run **MCP Server for Database Querying**, in the order you need it.
Commands marked *(unverified)* were written from documentation knowledge and have not been run in this build.

## 1. Knowledge you need (the minimum)

| Topic | What to understand | Why |
|---|---|---|
| Terminal | `cd` (move into a folder), `ls` (list files), `pwd` (show where you are) | Every step runs in Terminal |
| Python basics | A virtual environment (`.venv`) keeps this project's packages separate; `pip` installs them | Backend is Python |
| SQL basics | `SELECT columns FROM table WHERE condition` reads data | The server only allows reading |
| Databases | Tables hold rows and columns; a primary key identifies a row; a foreign key links tables | The sample data has 4 linked tables |
| MCP | A client (the AI app) discovers and calls tools offered by a server (this project). MCP itself does not write SQL | You connect a client to the server |
| `.env` files | A private text file of settings such as the database password. Never share or commit it | Keeps secrets out of code |

## 2. Software to install

| Software | Version | Check command | Install |
|---|---|---|---|
| Xcode Command Line Tools | any | `xcode-select -p` | `xcode-select --install` |
| Homebrew | any | `brew --version` | https://brew.sh |
| Python | 3.10 or newer (MCP SDK requirement; confirm in its docs) | `python3 --version` | `brew install python` |
| MySQL | 8.x | `mysql --version` | `brew install mysql` |
| MCP client | e.g. Claude Desktop | n/a | Needed only for the final end-to-end step |
| Node.js (optional) | LTS | `node --version` | `brew install node`; only for the MCP Inspector test tool |

Start MySQL and keep it running: `brew services start mysql`. Check: `brew services list` should show `mysql` as `started`.

## 3. Step-by-step commands

Run from the project root (the folder containing `backend/`, `database/`, `website/`) unless stated.

1. **Unzip and enter the project**
   `unzip mcp-database-query-server.zip && cd mcp-database-query-server`
   Expect: a folder with `backend`, `database`, `website`, `README.md`.
2. **Create and activate the virtual environment**
   `python3 -m venv .venv && source .venv/bin/activate`
   Expect: the prompt starts with `(.venv)`. Run `source .venv/bin/activate` again in every new terminal.
3. **Install dependencies**
   `python -m pip install --upgrade pip && pip install -r backend/requirements.txt`
   Expect: "Successfully installed ..." with mcp, SQLAlchemy, PyMySQL, python-dotenv, sqlglot, pytest.
4. **Set the read-only password** (before creating the user)
   Open `database/create_readonly_user.sql` and replace `change_me` with your own password.
5. **Create the tables, sample data and read-only user**
   ```
   mysql -u root -p < database/schema.sql
   mysql -u root -p < database/seed.sql
   mysql -u root -p < database/create_readonly_user.sql
   ```
   If your MySQL root account has no password (common after a Homebrew install), leave out `-p`.
   Expect: no output when successful.
6. **Create your settings file**
   `cp .env.example .env` then edit `.env` and set `DB_PASSWORD` to the same password as step 4.
7. **Verify the data**
   `mysql -u mcp_readonly -p company_analytics -e "SELECT COUNT(*) FROM orders;"`
   Expect: `6` (the seed has 5 customers, 5 products, 6 orders, 9 order items).
8. **Run the tests** (they do not need the database)
   `cd backend && pytest -q`
   Expect: all tests pass *(unverified)*.
9. **Start the server**
   `python -m app.server` (from `backend/`)
   Expect: no output; it waits for an MCP client. Press `Ctrl+C` to stop.
10. **Try the tools without an AI client** *(unverified)*
    `npx @modelcontextprotocol/inspector python -m app.server` (from `backend/`). Follow its on-screen link and call `list_tables`.
11. **Connect an MCP client**
    Use the JSON in README.md with your absolute paths (find them with `pwd`). Restart the client; the five tools should appear. Config format varies by client and version, so check its docs.
12. **Open the website**
    `open website/index.html`

## 4. Common errors

| Message | Likely cause | Fix |
|---|---|---|
| `command not found: brew` / `mysql` | Not installed or not on PATH | Install it; open a new terminal |
| `No module named 'app'` | Wrong folder | Run from `backend/` or set `PYTHONPATH` to the `backend` path |
| `No module named 'sqlglot'` (or other) | venv not active or install skipped | `source .venv/bin/activate`, then step 3 |
| `Access denied for user` | Wrong password | Make `.env` match the password in step 4; re-run `create_readonly_user.sql` |
| "Database is unavailable" | MySQL stopped or wrong host/port | `brew services start mysql`; check `.env` |
| `Can't connect to local MySQL server` | MySQL not running | `brew services start mysql` |
| Client shows no tools | Wrong absolute path or client not restarted | Fix paths, fully quit and reopen the client |
| Website download button does nothing | Zip not built | `python3 website/build_zip.py` |

## 5. Safety rules

- Never commit or share `.env`; it is listed in `.gitignore`.
- Keep the `mcp_readonly` user SELECT-only. Never connect the server with a root or write-enabled account.
- The sample data is fictional. Review privacy before pointing this at real data.

## 6. What has not been verified

Dependency versions, a live MySQL connection, the test results and an MCP client connection were not run in this build. Report the first error you see and fix it using section 4.
