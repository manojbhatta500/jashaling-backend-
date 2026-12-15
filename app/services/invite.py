from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.models.invite import Invite
from app.models.user import Users
from app.services import security
from app.services import mailer


INVITE_EXPIRE_HOURS = 48


def get_latest_unused_invite_by_mail(db:Session,email:str):
    statement = (
        select(Invite)
        .where(func.lower(Invite.email) == email.lower(), Invite.is_used == False)
        .order_by(Invite.created_at.desc())
    )
    return db.execute(statement=statement).scalars().first()


def get_latest_invite_by_mail(db:Session,email:str):
    # used or not, the newest invite row for this mail
    statement = (
        select(Invite)
        .where(func.lower(Invite.email) == email.lower())
        .order_by(Invite.created_at.desc())
    )
    return db.execute(statement=statement).scalars().first()


def is_invite_still_pending(invite:Invite)->bool:
    if invite.is_used == True:
        return False
    if invite.expires_at < datetime.utcnow():
        return False
    return True


def save_invite_and_send_mail(db:Session,email:str,user_type_id:int,invited_by_id:int):
    # one row per mail : if this mail has an old invite we reuse that row, else we add a new one
    code = security.generate_password(8)
    now = datetime.utcnow()

    invite = get_latest_invite_by_mail(db,email)
    if invite == None:
        invite = Invite(email=email)
        db.add(invite)

    invite.code_hash = security.make_hash(code)
    invite.user_type_id = user_type_id
    invite.invited_by_id = invited_by_id
    invite.is_used = False
    invite.created_at = now
    invite.expires_at = now + timedelta(hours=INVITE_EXPIRE_HOURS)
    db.flush()

    # if the mail fails this raises, and the router rolls back the invite
    mailer.send_demo_email(email, code)

    db.commit()
    db.refresh(invite)
    return invite


def check_invite_code(db:Session,email:str,code:str):
    # returns (invite, None) when valid, or (None, "reason") when not
    invite = get_latest_unused_invite_by_mail(db,email)
    if invite == None:
        return None, "no pending invite for this mail"

    if invite.expires_at < datetime.utcnow():
        return None, "invite code has expired, ask for a new invite"

    # people copy the code from the mail, so ignore spaces around it
    is_correct_code = security.check_hash_value(invite.code_hash,code.strip())
    if is_correct_code == False:
        return None, "invalid invite code"

    return invite, None


def accept_invite_and_create_user(db:Session,invite:Invite,password:str):
    new_user = Users(
        email=invite.email,
        password_hash=security.make_hash(password),
        user_type_id=invite.user_type_id,
    )
    db.add(new_user)
    invite.is_used = True
    db.commit()
    db.refresh(new_user)
    return new_user
