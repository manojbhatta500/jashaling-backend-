from app.db import SessionLocal
from app.services import auth
from app.all_users.services import all_users_service
from fastapi import Depends, HTTPException, APIRouter
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


router = APIRouter(prefix="/all-users",tags=["all users"])

bearer_scheme = HTTPBearer()


# superadmin only : list every user with their role (never returns password hash)
@router.get("/")
def get_all_users(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
  with SessionLocal() as db:
    try:
      caller = auth.get_current_user(db, credentials.credentials)
      auth.require_role(db, caller, "Superadmin")

      all_users = all_users_service.get_all_users_with_role_name(db)

      return {
          "status": "success",
          "count": len(all_users),
          "data": all_users,
      }

    except HTTPException:
      db.rollback()
      raise
    except Exception as e:
      db.rollback()
      raise HTTPException(status_code=400, detail=str(e))
