
from app.schemas  import user_schema
from app.db import SessionLocal
from app.models.user import Users
from app.services import user
from app.schemas import user_schema
from app.services import security 
from fastapi import Depends, HTTPException, status,HTTPException, APIRouter
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt



from pydantic import BaseModel, EmailStr
from app.services import security




router = APIRouter(prefix="/user",tags=["user"])



@router.post('/signup')
def signup(payload:user_schema.signin_payload):
    with SessionLocal() as db:
        try :
            if len(payload.password) < 8:
                    raise HTTPException(status_code=400, detail="password cannot be shorter then 8.")
            
            does_user_already_exist = user.does_user_exists_by_mail(db,payload.email)
            if does_user_already_exist :
                return user_schema.UserAlreadyExistsResponse("failed","user already exists by this mail")
            else : 
                covert_hash = security.make_hash(payload.password) 
                user.create_new_user_to_db(db,payload,hash=covert_hash)

                return {
                     "status": "success",
                     "message": "successfully  signed in new user"
                }
                   
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))                



@router.post("/login")
def login(payload: user_schema.Login_payload):
    if len(payload.password)< 8:
          return {
               "status": "failed",
               "message": "password cannot be less then 8 character"
          }

    with SessionLocal() as db:
        try:
            is_user_valid = user.does_user_exists_by_mail(db,payload.email)
            if is_user_valid == None:
                 return {
                      "status": "failed",
                      "message": f"this {payload.email} user does not exist"
                 }
            fetched_hashed_password = user.get_hash_password_by_email(db,payload.email)
            is_correct_password = security.check_hash_value(fetched_hashed_password,payload.password)

            if is_correct_password == False:
                 return {
                      "status": "failed",
                      "message": "invalid credentials"
                 }

            else:
                db_user = user.does_user_exists_by_mail(db, payload.email)
                token = security.create_access_token(
                    user_id=db_user.id,
                    role=str(db_user.user_type_id),
                )
                return {
                    "status": "success",
                    "access_token": token,
                    "token_type": "bearer",
                    "user": {
                        "id": db_user.id,
                        "email": db_user.email,
                        "user_type_id": db_user.user_type_id,
                    },
                }
                    
               
               
               
                  

        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))     
                   
   
    



bearer_scheme = HTTPBearer()


@router.get("/me")
def read_me(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
  token = credentials.credentials

  try:
    payload = security.decode_access_token(token)
  except jwt.PyJWTError:
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
    )

  user_id = payload.get("sub")
  if not user_id:
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid token payload",
    )

  with SessionLocal() as db:
    db_user = user.get_user_by_id(db, int(user_id))

  if db_user is None:
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="User not found",
    )

  return {
      "status": "success",
      "user": {
          "id": db_user.id,
          "email": db_user.email,
          "user_type_id": db_user.user_type_id,
      },
  }



        



class InvitePayload(BaseModel):
  email: EmailStr


@router.post("/invite")
def invite_route(
    payload: InvitePayload,
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
):
  token = credentials.credentials

  # 1. Decode and verify the JWT from the Bearer token
  try:
    token_data = security.decode_access_token(token)
  except jwt.PyJWTError:
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
    )

  caller_id = token_data.get("sub")
  print(f"the caller id output is :{caller_id}")
  if not caller_id:
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid token payload",
    )

  with SessionLocal() as db:
    # 2. Load the caller and check their role so random users can't invite
    caller = user.get_user_by_id(db, int(caller_id))
    if caller is None:
      raise HTTPException(
          status_code=status.HTTP_401_UNAUTHORIZED,
          detail="User not found",
      )

    if caller.user_type_id != 5:
      raise HTTPException(
          status_code=status.HTTP_403_FORBIDDEN,
          detail="Not allowed to send invitations",
      )

    # 3. Generate password and call your service helper
    temp_password = security.generate_password(15)
    sent, message = security.send_invitation(
        db=db,
        email=str(payload.email),
        password=temp_password,
    )

  if not sent:
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=message,
    )

  return {
      "status": "success",
      "detail": message,
  }

