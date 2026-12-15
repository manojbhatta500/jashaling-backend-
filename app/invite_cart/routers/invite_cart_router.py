from app.db import SessionLocal
from app.services import auth
from app.invite_cart.services import invite_cart_service
from fastapi import Depends, HTTPException, APIRouter
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


router = APIRouter(prefix="/invite-cart",tags=["invite cart"])

bearer_scheme = HTTPBearer()


# superadmin only : list every record of the invites table (never returns code hash)
@router.get("/")
def get_all_invites(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
  with SessionLocal() as db:
    try:
      caller = auth.get_current_user(db, credentials.credentials)
      auth.require_role(db, caller, "Superadmin")

      all_invites = invite_cart_service.get_all_invites_with_details(db)

      return {
          "status": "success",
          "count": len(all_invites),
          "data": all_invites,
      }

    except HTTPException:
      db.rollback()
      raise
    except Exception as e:
      db.rollback()
      raise HTTPException(status_code=400, detail=str(e))
