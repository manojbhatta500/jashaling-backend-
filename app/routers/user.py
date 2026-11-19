from fastapi import HTTPException, APIRouter

from app.schemas  import user_schema
from app.db import SessionLocal
from app.models.user import Users
from app.services import user
from app.schemas import user_schema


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


    
   






        


