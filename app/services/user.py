from sqlalchemy.orm import Session
from app.models.user import Users
from sqlalchemy import select
from app.schemas import user_schema



def does_user_exists_by_mail(db:Session,email)-> bool: 
    statement = select(Users).where(Users.email == email)
    user = db.execute(statement=statement).scalar_one_or_none()
    if user == None:
        return None
    else:
        return user

def get_hash_password_by_email(db:Session,email):
    statement = select(Users).where(Users.email == email)
    user = db.execute(statement=statement).scalar_one_or_none()
    if user == None:
            return None
    else:
            return user.password_hash



def create_new_user_to_db(db:Session,data: user_schema.signin_payload,hash:str):
    new_user = Users(
        email=data.email,
        password_hash= hash,
        user_type_id = data.user_type
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user



def get_user_by_id(db: Session, user_id: int):
  statement = select(Users).where(Users.id == user_id)
  return db.execute(statement=statement).scalar_one_or_none()        