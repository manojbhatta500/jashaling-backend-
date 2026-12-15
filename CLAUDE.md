# Jashaling API

FastAPI + SQLAlchemy 2.0 + Pydantic v2 + Postgres. Python 3.9 (no `X | None`, use `Optional`).

## Run

- server: `uvicorn app.main:app --reload` → docs at http://127.0.0.1:8000/docs
- tests: `.venv/bin/python -m pytest -q` (temp sqlite db + fake mailer, never touches real db or sends mail)

## Feature folders (the rule for ALL new work)

Every new feature lives in its own folder inside `app/`, small and checkable on its own:

```
app/<feature_name>/
  __init__.py
  models/     tables only this feature owns (empty __init__.py + comment if it reuses shared tables)
  routers/    <feature_name>_router.py  -> router = APIRouter(prefix="/<feature-name>", tags=[...])
  schemas/    <feature_name>_schema.py  -> request payloads (empty __init__.py + comment if none)
  services/   <feature_name>_service.py -> db functions, db: Session first
```

- One feature = one small job (usually one endpoint). Many small features beat one big one.
- A feature MAY import shared code from `app/` (`app.db`, `app.models`, `app.services.auth`, `app.services.security`, ...).
- A feature must NOT import from another feature folder. If two features need the same thing, it moves to shared `app/`.
- Register the router in `app/main.py`: `from app.<feature>.routers import <feature>_router` + `app.include_router(<feature>_router.router)`.
- Tests: `tests/test_<feature_name>.py`, using the shared fixtures in `tests/conftest.py`.
- Migration: the old flat folders below (`app/models`, `app/routers`, `app/schemas`, `app/services`) stay and keep working.
  Don't add new features there, and don't move old code unless asked.

Features so far:
- `all_users` (GET /all-users/, Superadmin only)
- `invite_cart` (GET /invite-cart/, Superadmin only, lists the `invites` table without `code_hash`)

## Layout (shared / older code)

- `app/models/`   SQLAlchemy tables (`Mapped` / `mapped_column`). New model → import it in `app/models/__init__.py`.
- `app/schemas/`  Pydantic request payloads.
- `app/services/` plain functions, `db: Session` first. add → commit → refresh → return.
- `app/routers/`  one `APIRouter(prefix=..., tags=[...])` per feature. New router → `include_router` in `app/main.py`.
- `app/services/auth.py` token → user and role checks for protected routes.
- tables are created by `Base.metadata.create_all` on startup; it does NOT alter existing tables.

## Code style (always follow, the owner wants to stay in control)

- Routes open their own session, no `Depends(get_db)`:
  ```python
  with SessionLocal() as db:
      try:
          ...
      except HTTPException:
          db.rollback()
          raise
      except Exception as e:
          db.rollback()
          raise HTTPException(status_code=400, detail=str(e))
  ```
- Module imports, called by module: `from app.services import user` → `user.does_user_exists_by_mail(db, email)`.
- Long descriptive function names. Simple explicit if/else. No clever abstractions.
- Responses are plain dicts: `{"status": "success", "message": ..., "data": ...}`.
- Protected route: `caller = auth.get_current_user(db, credentials.credentials)` then `auth.require_role(db, caller, "Superadmin")`.
- Roles are checked by name from the `user_type` table, never by hardcoded id.
- Never print or log passwords, codes or tokens.

## Every task (required)

1. Make the change in the style above.
2. Add or update tests in `tests/` and run `.venv/bin/python -m pytest -q`. All must pass.
3. Append an entry to `claude_agent.md` (append only, never edit old entries). Next version = last version + 0.1.
4. Fix only what was asked. Mention other problems you notice; don't fix them silently.
5. Don't commit unless asked. When asked, use the message `task <version>: <brief>`.

## Domain

User types: Superadmin, Engineer, Operator, Admin, Consumer (seeded in `app/seed.py`).
Invite flow: Superadmin `POST /invite/` → invitee `POST /invite/verify` → `POST /invite/accept` sets password → `POST /user/login`.
There is no public signup. Accounts are only created by accepting an invite.
One invite row per email: a pending invite blocks a new one (400), an expired invite is renewed in the same row.
`notes.txt` holds the owner's plans and upcoming tasks.

## Growth tracker

Only when the owner says "update growth tracker", edit `growth_tracker.md` (keep the same layout and icons):
- Top table: set the new date and totals. Growth = new total - the total that was there before (🟢 +n, 🔴 -n, ⚪ 0).
- Features table: one row per feature folder in `app/` (endpoint, lines in its folder, tests in `tests/test_<feature>.py`).
- History: add one new row at the top. Never change old rows. Same date as the last row → update that row, with growth still counted from the date before it.
- Backend only (Flutter has its own tracker). No notes or explanations in that file.

```bash
lines() { git ls-files -z -co --exclude-standard -- "$1" | xargs -0 awk 'END{print NR}'; }
lines 'app/*.py'; lines 'tests/*.py'                                                   # app code, test code (blank lines included)
git ls-files -z -co --exclude-standard -- 'app/*.py' 'tests/*.py' | xargs -0 awk 'NF && $1 !~ /^#/{k++} END{print k+0}'   # code only (no blanks, no comment lines)
git ls-files -co --exclude-standard -- 'app/*.py' 'tests/*.py' | wc -l                 # files
grep -rhE --include='*.py' '^@(router|app)\.(get|post|put|patch|delete)' app | wc -l   # endpoints
grep -rh --include='*.py' '__tablename__' app | wc -l                                  # tables
grep -rhE --include='*.py' '^def test_' tests | wc -l                                  # tests
```
