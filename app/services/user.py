from sqlalchemy.orm import Session
from app.models.user import Users
from sqlalchemy import select, func



def does_user_exists_by_mail(db:Session,email): 
    # exact mail first, so old accounts that differ only in capital letters still get their own user
    statement = select(Users).where(Users.email == email)
    user = db.execute(statement=statement).scalar_one_or_none()
    if user != None:
        return user

    # then the same mail with capital letters ignored
    statement = select(Users).where(func.lower(Users.email) == email.lower()).order_by(Users.id)
    return db.execute(statement=statement).scalars().first()

def get_hash_password_by_email(db:Session,email):
    user = does_user_exists_by_mail(db,email)
    if user == None:
            return None
    else:
            return user.password_hash



def get_user_by_id(db: Session, user_id: int):
  statement = select(Users).where(Users.id == user_id)
  return db.execute(statement=statement).scalar_one_or_none()        