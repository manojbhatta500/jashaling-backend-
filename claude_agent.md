this is file where every agent trackdown is done 

every task in this section 

task 0.1  and each time 0.1 version 

so it means and after 0.99 we get into 1 and then 1.1 and each 

task :  0.1
task-berief: fixed http exception in this file eg (app.py )
task-detail: berief of code 
previous-code : a berief off previous code 
updated-code : a new changed code 
tested : test automatic and reason  with internal 
theme: a conclusion and move on 


every time some code changed we save it and hence we only append to this file 


--------------------------------------------------------------------------------

task : 0.1
task-berief: fixed http exception + auth bugs in (app/routers/user.py, app/schemas/user_schema.py, app/services/security.py)
task-detail:
  - signup + login : HTTPException raised inside try was swallowed by `except Exception` and came back as "400: ..." text.
    login also used `str(e)` with no `e` defined.
  - login print was logging the plain password.
  - /me + /invite used hardcoded user_type ids (5..9) to get role names.
  - UserAlreadyExistsResponse was a plain class with no __init__ -> crash on signup when mail already used.
  - old /user/invite gave every invited user user_type_id=5 (Superadmin).
previous-code:
  except Exception as e: db.rollback(); raise HTTPException(400, str(e))    # caught our own HTTPException too
  if id == 5: return 'Superadmin' elif id == 6 ...                          # hardcoded ids
  if caller.user_type_id != 5                                               # hardcoded superadmin check
  class UserAlreadyExistsResponse:                                          # not pydantic
updated-code:
  except HTTPException: db.rollback(); raise        # added before `except Exception as e`
  get_user_type_from_user_id(db, id) -> looks up user_type table, returns record.name
  superadmin check -> role name == "Superadmin"
  class UserAlreadyExistsResponse(BaseModel) + called with status=, message=
  print only shows email, no password
tested: yes - app imports cleanly (python -c "import app.main"). endpoints re-tested in task 0.2 test run.
theme: errors now come back with the real message and status, roles come from db not magic numbers. move on to invite flow.

--------------------------------------------------------------------------------

task : 0.2
task-berief: built invite flow from notes.txt (new: app/models/invite.py, app/schemas/invite_schema.py,
             app/services/invite.py, app/routers/invite.py) and removed old /user/invite + security.send_invitation
task-detail:
  flow:
    1. POST /invite/          (bearer token, Superadmin only) {email, user_type_id}
         -> checks role exists + mail not already a user
         -> old pending invites for that mail are marked used
         -> saves Invite (bcrypt-hashed 8 char code, expires in 48h) and mails the code
         -> if mail fails, invite is rolled back (nothing saved)
    2. POST /invite/verify    {email, code}            -> says if code is valid + which role
    3. POST /invite/accept    {email, code, password}  -> creates Users with invited role, marks invite used
    4. POST /user/login       unchanged
  table `invites` gets created by Base.metadata.create_all on next app start.
previous-code:
  /user/invite created the user instantly with a random temp password (mailed in plain text) and user_type_id=5.
updated-code:
  pending + expiring + one time invite code, user sets own password. code is stored hashed, never plain.
tested: yes - automatic script against a temp sqlite db with mailer stubbed (no real db / mail touched).
  passed: non-superadmin 403, bad role 400, existing user 400, invite ok, old code dead after resend,
  wrong code 400, verify ok, short password 400, accept ok, code reuse 400, login ok, /me shows "Engineer",
  wrong password 400, expired code 400, smtp failure leaves 0 invite rows.
theme: invite flow matches notes.txt. next: maybe a resend/list-pending-invites endpoint for superadmin.

--------------------------------------------------------------------------------

task : 0.3
task-berief: faster iteration setup - CLAUDE.md, shared auth helper (app/services/auth.py), pytest suite (tests/), requirements.txt
task-detail:
  - CLAUDE.md : auto-loaded by Claude every session. holds run/test commands, layout, code style, and the
    "every task" checklist (change -> test -> append claude_agent.md -> no silent extra fixes -> commit only when asked).
  - app/services/auth.py :
      get_current_user(db, token) -> user or 401
      get_role_name(db, user_type_id) -> role name
      require_role(db, user, "Superadmin") -> 403 if not that role
    /user/me and /invite/ now use it instead of copying the token decode block.
    get_user_type_from_user_id removed from routers/user.py (moved to auth.get_role_name).
  - tests/ : conftest.py points DATABASE_URL to a temp sqlite file and fakes the mailer (fixture sent_mails).
    test_user.py (7 tests) + test_invite.py (10 tests). run: .venv/bin/python -m pytest -q
  - requirements.txt from pip freeze (pytest + httpx installed into .venv). .pytest_cache/ added to .gitignore.
previous-code:
  each protected route had ~25 lines of decode token -> check sub -> load user -> check role.
  testing = manual in /docs.
updated-code:
  caller = auth.get_current_user(db, credentials.credentials)
  auth.require_role(db, caller, "Superadmin")
tested: yes - 17 passed in ~7s (login ok/bad/unknown/short, /me ok/bad token/no token, signup + duplicate,
  full invite flow, non-superadmin 403, no token, unknown role, existing user, wrong code, resend kills old code,
  expired code, short password, mail failure saves nothing).
theme: every future task is now change -> pytest -> log. one command proves nothing broke.

--------------------------------------------------------------------------------

task : 0.4
task-berief: first feature folder app/all_users -> GET /all-users/ (Superadmin only) + feature-folder rule in CLAUDE.md
task-detail:
  - new structure : app/all_users/{models,routers,schemas,services}
      models/__init__.py   -> empty, reuses shared Users / UserType from app/models/user.py
      schemas/__init__.py  -> empty, GET has no payload
      services/all_users_service.py -> get_all_users_with_role_name(db) : one join query Users + UserType.name
      routers/all_users_router.py   -> GET /all-users/ , auth.get_current_user + auth.require_role("Superadmin")
  - response : {"status": "success", "count": n, "data": [{id, email, user_type_id, user_type, created_at}]}
    password_hash is never returned.
  - registered in app/main.py.
  - CLAUDE.md : new "Feature folders" section = rule for all new work. features can use shared app/ code,
    never another feature. old flat folders stay as they are (slow migration).
previous-code:
  no endpoint to list users.
updated-code:
  GET /all-users/ lives fully inside app/all_users.
tested: yes - tests/test_all_users.py (4 new) : superadmin gets list with role names + exact fields,
  no password/hash in response, engineer 403, no token 401/403. full suite 21 passed in ~8s.
theme: first feature built the new way. next features copy this folder shape.

--------------------------------------------------------------------------------

task : 0.5
task-berief: new feature folder app/invite_cart -> GET /invite-cart/ (Superadmin only), lists every record of the invites table
task-detail:
  - services/invite_cart_service.py -> get_all_invites_with_details(db) : one join query Invite + UserType.name + inviter email, newest first
  - routers/invite_cart_router.py   -> GET /invite-cart/ , auth.get_current_user + auth.require_role("Superadmin")
  - models/ and schemas/ are empty (reuses shared Invite table, GET has no payload)
  - response : {"status": "success", "count": n, "data": [{id, email, user_type_id, user_type, invited_by_id,
    invited_by_email, is_used, is_expired, expires_at, created_at}]}
  - code_hash is never returned. is_expired is calculated from expires_at, it is not a db column.
  - note : is_used is also true for old invites replaced by a resend, not only accepted ones.
  - registered in app/main.py, added to "Features so far" in CLAUDE.md.
previous-code:
  no endpoint to see the invites table.
updated-code:
  GET /invite-cart/ lives fully inside app/invite_cart.
tested: yes - tests/test_invite_cart.py (6 new) : exact fields + count matches table, accepted invite is_used true,
  old invite is_expired true, no code/hash in response, engineer 403, no token / fake token rejected. full suite 27 passed.
theme: superadmin can now see all invites. next: maybe cancel an invite, or tell "accepted" apart from "replaced".

--------------------------------------------------------------------------------

task : 0.6
task-berief: one invite row per email (app/services/invite.py, app/routers/invite.py)
task-detail:
  - POST /invite/ for a mail that already has a pending invite -> 400 "this email already has a pending invite". no mail sent.
  - if the old invite is expired -> the SAME row is reused with a new code, role, inviter, created_at and expires_at.
  - if the mail fails, the old row stays as it was.
  - GET /invite-cart/ now sorts by created_at (a renewed row keeps its old id, so id order was no longer newest first).
  - rule is checked in code only, the db has no unique constraint on invites.email yet.
  - duplicate rows made before this change are still in the real db, not touched.
previous-code:
  mark_old_invites_as_used(db,email) then always add a new Invite row -> same mail many times in the table.
updated-code:
  get_latest_invite_by_mail + is_invite_still_pending -> 400, else save_invite_and_send_mail (reuse row or add new).
tested: yes - test_resend_kills_old_code replaced (old behaviour). new : cannot invite same mail twice, expired invite
  reuses same row, mail failure keeps old row. full suite 29 passed.
theme: one email = one invite. next: clean the old duplicate row in real db, then add unique constraint on email.

--------------------------------------------------------------------------------

task : 0.7
task-berief: added growth_tracker.md (size of backend + flutter over time)
task-detail: one table row per update, with the counting commands saved in the file. rule added in CLAUDE.md :
  update it only when the owner asks, add a new row, never change old rows.
previous-code: nothing tracked the size of the system.
updated-code: no app code changed, only growth_tracker.md and CLAUDE.md.
tested: the saved commands were run and match the first row. pytest not run, no python code changed.
theme: first count 2026-12-15 = 12,024 lines (python 1,409 + dart 10,615).

--------------------------------------------------------------------------------

task : 0.8
task-berief: growth_tracker.md is now backend only and minimal
task-detail: one short dated section with icons. flutter numbers removed (it has its own tracker). counting commands moved to CLAUDE.md.
previous-code: one wide table with backend + flutter + notes.
updated-code: no app code changed, only growth_tracker.md and CLAUDE.md.
tested: commands in CLAUDE.md were run and match the file. pytest not run, no python code changed.
theme: backend 2026-12-15 = 1,409 lines.

--------------------------------------------------------------------------------

task : 0.9
task-berief: growth_tracker.md now uses the same table layout as the flutter tracker, with growth + history
task-detail: top table (total + growth since 24 Nov 2026) and history table. old numbers were counted from the real git commits.
  update rule in CLAUDE.md changed to match the new layout.
previous-code: one list of totals, no growth, no history.
updated-code: no app code changed, only growth_tracker.md and CLAUDE.md.
tested: commands in CLAUDE.md were run and match the file. pytest not run, no python code changed.
theme: backend 240 lines (18 Nov) -> 1,409 lines (15 Dec).

--------------------------------------------------------------------------------

task : 0.10
task-berief: added a features table to growth_tracker.md
task-detail: one row per feature folder with endpoint, lines and tests. rule added in CLAUDE.md so it is refreshed on every update.
previous-code: only the number of features was shown, not their names.
updated-code: no app code changed, only growth_tracker.md and CLAUDE.md.
tested: lines and tests counted from the real files. pytest not run, no python code changed.
theme: 2 features so far : all_users, invite_cart.

--------------------------------------------------------------------------------

task : 0.11
task-berief: checked POST /invite/verify + POST /invite/accept with normal and awkward inputs, fixed 5 weak spots
             (app/services/invite.py, app/routers/invite.py)
task-detail:
  - spaces or a new line around the code are ignored (people copy it from the mail).
  - invite lookup ignores capital letters in the email. POST /invite/ uses the same rule, so Big@x.com and big@x.com = one invite.
  - accept : password with only spaces -> 400, password over 72 bytes -> 400 (bcrypt ignored the rest silently).
  - accept : two requests at the same moment -> clean 400 "A user with this email already exists" instead of raw database error text.
  - not changed : /user/login is still case sensitive for email. user is saved with the email as written in the invite.
previous-code:
  Invite.email == email , check_hash_value(hash, code) , only a "shorter then 8" password check.
updated-code:
  func.lower(Invite.email) == email.lower() , code.strip() , 2 extra password checks , except IntegrityError.
tested: yes - about 30 manual probes on a temp db, then 5 new tests in tests/test_invite.py. full suite 34 passed.
  not run against the real postgres.
theme: onboarding endpoints are ready for flutter. next: make login ignore capital letters too, remove public signup.

--------------------------------------------------------------------------------

task : 0.12
task-berief: login ignores capital letters in the email (app/services/user.py)
task-detail:
  - does_user_exists_by_mail : looks for the exact mail first, then the same mail with capital letters ignored.
  - get_hash_password_by_email now uses does_user_exists_by_mail, so the password and the user always come from the same row.
  - signup, invite and accept use the same function, so the same mail in other letters now counts as an existing user there too.
  - password is still case sensitive. no data in the db was changed.
previous-code:
  select(Users).where(Users.email == email) in both functions.
updated-code:
  exact match first, then func.lower(Users.email) == email.lower().
tested: yes - 5 new tests : login with any capitals, wrong password capitals 400, old accounts differing only in capitals
  stay separate, signup duplicate, invite existing user 400. full suite 39 passed. not run against the real postgres.
theme: email rule is the same everywhere now. next: remove public signup (anyone can make a Superadmin).

--------------------------------------------------------------------------------

task : 0.13
task-berief: removed public signup (POST /user/signup)
task-detail:
  - anyone could call it and choose their own user_type, so anyone could become Superadmin. accounts now only come from invites.
  - also removed the code only signup used : create_new_user_to_db, signin_payload, UserAlreadyExistsResponse.
  - existing users are not touched.
  - note : a brand new empty db now has no way to create the first Superadmin by api.
previous-code:
  POST /user/signup {email, password, user_type} -> user created, no token needed.
updated-code:
  route is gone -> 404. CLAUDE.md says there is no public signup.
tested: yes - 2 signup tests replaced by 1 that checks 404 and that no user is created. full suite 38 passed.
theme: invite is the only way in. next: protect POST + DELETE /user-types/, and a safe way to create the first Superadmin.
