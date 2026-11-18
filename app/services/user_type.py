from app.schemas.user_type import UserTypeCreate
from app.models.user import UserType

from sqlalchemy.orm import Session


def create_new_user_type(db:Session,data : UserTypeCreate):
    new_record = UserType(name=data.name,desc=data.desc)
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    return new_record

def get_all_user_type(db:Session):
    all_records = db.query(UserType).all()
    return all_records

def get_user_type_by_id(db:Session,id:int):
    record = db.get(UserType,id)
    return record

def delete_user_type_by_id(db:Session,id):
    record = db.get(UserType,id)
    if not record :
        return None
    db.delete(record)
    db.commit()
    return record.name