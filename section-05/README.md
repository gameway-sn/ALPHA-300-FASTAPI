# FastAPI Section 05 — PostgreSQL & Raw SQL

A code-along social posts API for Section 05 of the FastAPI master curriculum. This is a learning project, not a production-ready service. It follows the original course (02:24:11–04:31:18) using Psycopg 3, Pydantic 2 and safe connection management. SQLAlchemy is intentionally reserved for Section 06.

## Structure

```text
fastapi-section-05/
├── main.py                       # Parts C/D: five CRUD endpoints
├── database.py                   # Part B: connection factory
├── examples/
│   ├── __init__.py
│   ├── connection_demo.py        # Part B: execute and fetch
│   └── transaction_demo.py       # Part D: commit and rollback
├── sql/
│   ├── 01_create_database.sql    # Part A: application database
│   ├── 02_create_posts.sql       # Part A: schema and sample data
│   └── 03_sql_recap.sql          # Part A: query demonstrations
├── requests.http                 # Optional REST Client requests
├── requirements.txt
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.10+ and a running PostgreSQL server (10+ for identity columns; use a supported PostgreSQL release).
- pgAdmin or another SQL client.
- A PostgreSQL login with permission to create the learning database/table and perform CRUD. The default local `postgres` role is used for convenience; do not use a superuser for a production API.

Run all terminal commands from this project folder.

## 1. Install dependencies

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 2. Part A — SQL setup

1. In pgAdmin, connect to your existing server and open a query tool in the `postgres` database. Run `sql/01_create_database.sql` on its own with autocommit enabled. If `fastapi` already exists, skip this file.
2. Refresh databases, open a **new** query tool inside `fastapi`, and run `SELECT current_database();`. Confirm it says `fastapi` before running any setup SQL.
3. Run `sql/02_create_posts.sql` in that database to create the table and optional sample rows. If you created `posts` earlier, the script does not replace or migrate it; check that its five columns match. The original SERIAL ID also works with this API.
4. Run `sql/03_sql_recap.sql` to revise filters, ordering, pagination and `RETURNING`. Its write demonstrations use a temporary table and roll back, leaving your real posts untouched.

## 3. Part B — Database connection

Set the password in the same terminal in which you will run the scripts and API. Replace the placeholder, never paste a real password into committed files. For a local learning setup only:

Windows PowerShell:

```powershell
$env:DB_PASSWORD = "your_postgres_password"
```

macOS/Linux:

```bash
export DB_PASSWORD="your_postgres_password"
```

These variables apply to the current shell and its child processes. For other terminals, set them again. The command may be recorded in shell history; avoid using production credentials here. Optional overrides: `DB_HOST` (localhost), `DB_PORT` (5432), `DB_NAME` (fastapi), `DB_USER` (postgres). If you use another database name, run the SQL setup in that database instead. The app expects the `public` schema on your search path (the normal default).

```bash
python -m examples.connection_demo
```

Read `database.py` first, then the demo. Observe tuple rows, dictionary rows, the difference between `execute()` and fetching, and the cursor's advancing result position. If the query finds no rows, `fetchone()` returns `None`. Sample IDs may differ.

## 4. Part C — Run the CRUD API

```bash
python -m uvicorn main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs). Read `main.py` in source-course order: GET all → POST → GET one → DELETE → PUT. Each route uses parameterized SQL and a request-specific connection.

| Method | URL | Success | SQL |
|---|---|---|---|
| GET | `/posts` | 200 | SELECT + fetchall |
| POST | `/posts` | 201 | INSERT + RETURNING + fetchone |
| GET | `/posts/{id}` | 200 | SELECT + WHERE + fetchone |
| DELETE | `/posts/{id}` | 204 (empty body) | DELETE + RETURNING |
| PUT | `/posts/{id}` | 200 | UPDATE + RETURNING |

Example POST body:

```json
{
  "title": "Ram's first post",
  "content": "Learning FastAPI and PostgreSQL"
}
```

Use the ID returned by POST for subsequent GET, PUT and DELETE requests. PUT requires title and content; omitting published resets it to true. Missing records return 404; invalid path IDs or missing required request fields return 422. IDs and timestamps are database-generated. Restart the app to verify that committed posts persist.

`requests.http` contains the same requests for the optional VS Code REST Client extension. Set `postId` to the ID of a newly created disposable post before running PUT or DELETE. Do not delete existing data unintentionally.

### Key pattern

```python
with get_connection() as conn:
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM posts WHERE id = %s", (post_id,))
        row = cursor.fetchone()
```

Do not interpolate user input into SQL. Use `%s` for values of all supported types, and `(value,)` for a single positional parameter. Fetching a row from `RETURNING` is not the same as committing it.

## 5. Part D — Transactions and safe lifecycle

Use the same configured terminal (or stop Uvicorn with Ctrl+C first):

```bash
python -m examples.transaction_demo
```

The demonstration uses a temporary table rather than changing your actual posts. It shows an explicit commit, explicit rollback, a NOT NULL violation and automatic rollback when an exception escapes a transaction context. Only the first committed example row should remain in the temporary table before the connection closes. Rollbacks can leave identity sequence gaps.

In the final CRUD app, explicit `conn.commit()` calls are removed because Psycopg 3's connection context manager commits on normal exit, rolls back on exceptional exit, and closes the connection in either case. The cursor context closes the cursor. Do not catch and suppress database failures inside the transaction context if you need rollback. Never share a global cursor across concurrent requests.

Connection pooling and async I/O are conceptual in this section. A pool reuses physical connections with bounded capacity. Our synchronous driver is intentionally paired with ordinary `def` FastAPI routes. Using blocking database calls directly in `async def` can block the event loop. SQLAlchemy pooling, sessions and dependency injection come next; the app does not implement a pool or async driver yet.

## 6. Code-along verification

- GET all returns the sample rows, or `[]` if none exist.
- POST creates a row and returns the generated ID and timestamp.
- GET by the returned ID retrieves that row.
- PUT updates only that row. ID and creation timestamp stay unchanged.
- DELETE returns 204 with no body; subsequent GET returns 404.
- Invalid ID and incomplete request body return 422.
- Transaction demo leaves no permanent rows in the application database.

This is a code-along verification checklist, not the independent cumulative assignment.

## 7. Publish to GitHub

Create an empty GitHub repository (no auto-generated README). From this folder:

```bash
git init
git add .
git status
git commit -m "Complete FastAPI Section 05: PostgreSQL and raw SQL"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Replace the remote URL with your actual repository URL. Inspect `git status` before committing; confirm no passwords, virtual environments or local secrets are staged. If adding this project to an existing course repository instead, copy the folder into that repository and use its existing Git remote (do not create a nested Git repository).

## References and scope

- Original course: [PostgreSQL introduction and raw SQL](https://www.youtube.com/watch?v=0sOvCWFmrtA&t=8651s).
- [Psycopg 3 basic usage](https://www.psycopg.org/psycopg3/docs/basic/usage.html), [transaction management](https://www.psycopg.org/psycopg3/docs/basic/transactions.html), [concurrent operations](https://www.psycopg.org/psycopg3/docs/advanced/async.html).
- [FastAPI concurrency guidance](https://fastapi.tiangolo.com/async/).

Modernizations from the original course: identity column, Psycopg 3 rather than Psycopg 2, correct single-element parameter tuple without converting IDs to strings, environment-based password, one connection per request, and automatic transaction cleanup. Pydantic response schemas, authentication, migrations and production configuration are deliberately deferred to their curriculum sections.
