from passlib.hash import bcrypt
import os 
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
import jwt
import secrets
import string
from app.services import  user
from app.services import mailer
from sqlalchemy.orm import Session
from app.models.user import Users





load_dotenv()

secret = os.getenv("SECRET_KEY")
algorithm = os.getenv("ALGORITHM")





def create_access_token(user_id: int, role: str, expires_minutes: int = 12000) -> str:
  now = datetime.now(timezone.utc)
  payload = {
      "sub": str(user_id),  # standard subject claim (kept as string)
      "role": role,  # your user_type / role name
      "iat": now,  # issued-at timestamp
      "exp": now + timedelta(minutes=expires_minutes),  # expiration timestamp
  }
  return jwt.encode(payload, secret, algorithm=algorithm)


def decode_access_token(token: str) -> dict:
  # Raises jwt.ExpiredSignatureError or jwt.InvalidTokenError if invalid/expired
  return jwt.decode(token, secret, algorithms=[algorithm])





def make_hash(password):
    hashed_pd = bcrypt.hash(password)
    return hashed_pd

def check_hash_value(hash_value,password)->bool:
    return bcrypt.verify(password,hash_value)









def generate_password(length: int = 15) -> str:
  alphabet = string.ascii_letters + string.digits
  chars = []
  for _ in range(length):
    chars.append(secrets.choice(alphabet))
  return "".join(chars)

#print(generate_password(15))




def send_invitation(
    db: Session,
    email: str,
    password: str,
    user_type_id: int = 5,
):
  existing_user = user.does_user_exists_by_mail(db, email)
  if existing_user:
    return False, "A user with this email already exists"

  hashed_password = make_hash(password)
  new_user = Users(
      email=email,
      password_hash=hashed_password,
      user_type_id=user_type_id,
  )
  db.add(new_user)
  db.commit()
  db.refresh(new_user)

  mailer.send_demo_email(email, password)
  return True, "User created and invitation email sent"
