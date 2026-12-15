from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.services import security
from app.services import user
from app.services import user_type as user_type_service
import jwt


def get_current_user(db:Session,token:str):
  # token -> user from db, or 401
  try:
    token_data = security.decode_access_token(token)
  except jwt.PyJWTError:
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
    )

  user_id = token_data.get("sub")
  if not user_id:
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid token payload",
    )

  db_user = user.get_user_by_id(db, int(user_id))
  if db_user is None:
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="User not found",
    )

  return db_user


def get_role_name(db:Session,user_type_id:int)->str:
  record = user_type_service.get_user_type_by_id(db=db, id=user_type_id)
  if record is None:
    return "unknown"
  else:
    return record.name


def require_role(db:Session,db_user,role_name:str):
  # 403 if the user is not this role
  user_role = get_role_name(db, db_user.user_type_id)
  if user_role != role_name:
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=f"only {role_name} can do this",
    )
  return user_role
