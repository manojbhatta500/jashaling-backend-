
from app.schemas  import user_schema
from app.db import SessionLocal
from app.models.user import Users
from app.services import user
from app.schemas import user_schema
from app.services import security
from app.services import auth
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
                return user_schema.UserAlreadyExistsResponse(status="failed",message="user already exists by this mail")
            else : 
                covert_hash = security.make_hash(payload.password) 
                user.create_new_user_to_db(db,payload,hash=covert_hash)

                return {
                     "status": "success",
                     "message": "successfully  signed in new user"
                }

        except HTTPException:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))                



@router.post("/login")
def login(payload: user_schema.Login_payload):
    print(f"debugging login logger : {payload.email}")
    if len(payload.password)< 8:
          raise HTTPException(status_code=400, detail="password cannot be less then 8 characters")     


    with SessionLocal() as db:
        try:
            is_user_valid = user.does_user_exists_by_mail(db,payload.email)
            if is_user_valid == None:
                raise HTTPException(status_code=400, detail=f"this {payload.email} user does not exist")     

            fetched_hashed_password = user.get_hash_password_by_email(db,payload.email)
            is_correct_password = security.check_hash_value(fetched_hashed_password,payload.password)

            if is_correct_password == False:
                raise HTTPException(status_code=400, detail="invalid password. please try again")     

            else:
                print("inside the else statement with corretc password")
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
                    
               
               
               
                  

        except HTTPException:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))
                   
   
    



bearer_scheme = HTTPBearer()


@router.get("/me")
def read_me(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
  with SessionLocal() as db:
    db_user = auth.get_current_user(db, credentials.credentials)
    user_type = auth.get_role_name(db, db_user.user_type_id)

  return {
      "status": "success",
      "user": {
          "id": db_user.id,
          "email": db_user.email,
          "user_type_id": db_user.user_type_id,
          "user_type":user_type
      },
  }
