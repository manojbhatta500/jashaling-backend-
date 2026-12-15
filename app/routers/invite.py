from app.db import SessionLocal
from app.schemas import invite_schema
from app.services import invite
from app.services import user
from app.services import auth
from app.services import user_type as user_type_service
from fastapi import Depends, HTTPException, status, APIRouter
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.exc import IntegrityError


router = APIRouter(prefix="/invite",tags=["invite"])

bearer_scheme = HTTPBearer()


# step 1 : superadmin sends invite (email + role) -> pending invite saved + code mailed
@router.post("/")
def create_invite(
    payload: invite_schema.create_invite_payload,
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
):
  with SessionLocal() as db:
    try:
      caller = auth.get_current_user(db, credentials.credentials)
      auth.require_role(db, caller, "Superadmin")

      invite_role = user_type_service.get_user_type_by_id(db=db, id=payload.user_type_id)
      if invite_role is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="user type by this id not found",
        )

      already_user = user.does_user_exists_by_mail(db, str(payload.email))
      if already_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists",
        )

      old_invite = invite.get_latest_invite_by_mail(db, str(payload.email))
      if old_invite is not None and invite.is_invite_still_pending(old_invite):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="this email already has a pending invite",
        )

      new_invite = invite.save_invite_and_send_mail(
          db=db,
          email=str(payload.email),
          user_type_id=payload.user_type_id,
          invited_by_id=caller.id,
      )

      return {
          "status": "success",
          "message": f"invite sent to {new_invite.email} as {invite_role.name}",
          "expires_at": new_invite.expires_at,
      }

    except HTTPException:
      db.rollback()
      raise
    except Exception as e:
      db.rollback()
      raise HTTPException(status_code=400, detail=str(e))


# step 2 : invited person submits email + code -> backend says if it is valid
@router.post("/verify")
def verify_invite(payload: invite_schema.verify_invite_payload):
  with SessionLocal() as db:
    try:
      valid_invite, reason = invite.check_invite_code(db, str(payload.email), payload.code)
      if valid_invite is None:
        raise HTTPException(status_code=400, detail=reason)

      return {
          "status": "success",
          "message": "invite code is valid, now set your password",
          "email": valid_invite.email,
          "user_type": valid_invite.user_type.name,
      }

    except HTTPException:
      raise
    except Exception as e:
      raise HTTPException(status_code=400, detail=str(e))


# step 3 : invited person sets password -> user created with invited role, invite marked used
@router.post("/accept")
def accept_invite(payload: invite_schema.accept_invite_payload):
  if len(payload.password) < 8:
    raise HTTPException(status_code=400, detail="password cannot be less then 8 characters")
  if payload.password.strip() == "":
    raise HTTPException(status_code=400, detail="password cannot be only spaces")
  # bcrypt ignores everything after 72 bytes, so we say no instead of cutting it silently
  if len(payload.password.encode("utf-8")) > 72:
    raise HTTPException(status_code=400, detail="password is too long, maximum is 72 characters")

  with SessionLocal() as db:
    try:
      valid_invite, reason = invite.check_invite_code(db, str(payload.email), payload.code)
      if valid_invite is None:
        raise HTTPException(status_code=400, detail=reason)

      already_user = user.does_user_exists_by_mail(db, valid_invite.email)
      if already_user:
        raise HTTPException(status_code=400, detail="A user with this email already exists")

      new_user = invite.accept_invite_and_create_user(db, valid_invite, payload.password)

      return {
          "status": "success",
          "message": "account created, you can now login",
          "user": {
              "id": new_user.id,
              "email": new_user.email,
              "user_type_id": new_user.user_type_id,
          },
      }

    except HTTPException:
      db.rollback()
      raise
    except IntegrityError:
      # two accepts at the same moment (double click) : only the first one creates the user
      db.rollback()
      raise HTTPException(status_code=400, detail="A user with this email already exists")
    except Exception as e:
      db.rollback()
      raise HTTPException(status_code=400, detail=str(e))

# step 4 : login stays the same -> POST /user/login
