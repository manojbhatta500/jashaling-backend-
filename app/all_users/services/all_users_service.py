from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.user import Users, UserType


def get_all_users_with_role_name(db:Session):
    # one query : every user + their role name, oldest first
    statement = (
        select(Users, UserType.name)
        .join(UserType, Users.user_type_id == UserType.id)
        .order_by(Users.id)
    )
    rows = db.execute(statement=statement).all()

    all_users = []
    for db_user, role_name in rows:
        all_users.append({
            "id": db_user.id,
            "email": db_user.email,
            "user_type_id": db_user.user_type_id,
            "user_type": role_name,
            "created_at": db_user.created_at,
        })
    return all_users
