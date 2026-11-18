from app.db import SessionLocal
import app.models
from fastapi import APIRouter, HTTPException

from app.services.user_type import( create_new_user_type,
                                   get_all_user_type,
                                   get_user_type_by_id,
                                   delete_user_type_by_id
                                   )
from app.schemas.user_type import UserTypeCreate


# Create a mini router for user-types
router = APIRouter(prefix="/user-types", tags=["User Types"])


@router.post("/")
def create_user_type(payload :UserTypeCreate):
  with SessionLocal() as db:
    try:
        new_user_type = create_new_user_type(db=db,data=payload)
        return {
          "status": "success",
          "message": f"Successfully added '{new_user_type.name}'!",
          "id": new_user_type.id,
          }
    except Exception as e:
      db.rollback()
      raise HTTPException(status_code=400, detail=str(e))


@router.get("/")
def get_user_types():
  with SessionLocal() as db:
    try:
      records = get_all_user_type(db=db)
      return {"status": "success", "count": len(records), "data": records}
    except Exception as e:
      db.rollback()
      raise HTTPException(status_code=400, detail=str(e))


@router.get("/{user_type_id}")
def get_user_types_by_id(user_type_id: int):
  with SessionLocal() as db:
    try:
      record = get_user_type_by_id(db=db,id=user_type_id)
      if not record:
        raise HTTPException(
            status_code=404, detail="user type by this id not found"
        )
      return {"status": "success", "data": record}
    except Exception as e:
      raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{user_type_id}")
def delete_user_type(user_type_id: int):
  with SessionLocal() as db:
    try:
      record = delete_user_type_by_id(db=db,id=user_type_id)
      if not record:
        raise HTTPException(status_code=404, detail="User type not found")
      
      return {
          "status": "success",
          "message": f"Successfully deleted '{record}'!",
      }
    except Exception as e:
      db.rollback()
      raise HTTPException(status_code=400, detail=str(e))