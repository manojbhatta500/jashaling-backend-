from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.invite import Invite
from app.models.user import Users, UserType


def get_all_invites_with_details(db:Session):
    # one query : every invite + role name + mail of who sent it, newest first
    statement = (
        select(Invite, UserType.name, Users.email)
        .join(UserType, Invite.user_type_id == UserType.id)
        .join(Users, Invite.invited_by_id == Users.id)
        .order_by(Invite.created_at.desc())
    )
    rows = db.execute(statement=statement).all()

    now = datetime.utcnow()
    all_invites = []
    for invite_row, role_name, invited_by_email in rows:
        # code_hash is left out on purpose, it must never leave the backend
        all_invites.append({
            "id": invite_row.id,
            "email": invite_row.email,
            "user_type_id": invite_row.user_type_id,
            "user_type": role_name,
            "invited_by_id": invite_row.invited_by_id,
            "invited_by_email": invited_by_email,
            "is_used": invite_row.is_used,
            "is_expired": invite_row.expires_at < now,
            "expires_at": invite_row.expires_at,
            "created_at": invite_row.created_at,
        })
    return all_invites
