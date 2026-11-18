from app.db import Base
from datetime import datetime
from sqlalchemy import String ,ForeignKey ,DateTime
from sqlalchemy.orm import Mapped, mapped_column ,relationship


class UserType(Base):
  __tablename__ = "user_type"

  id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
  name: Mapped[str] = mapped_column(String(10), unique=True, nullable=False)
  desc: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)


class Users(Base):
  __tablename__ = "users"

  id : Mapped[int] = mapped_column(primary_key=True,autoincrement=True)
  email : Mapped[str] = mapped_column(String(255),unique=True,nullable=False)
  password_hash : Mapped[str] = mapped_column(String(300),nullable=False)
  user_type_id : Mapped[int] = mapped_column(
    ForeignKey("user_type.id"),nullable=False
  )
  created_at : Mapped[DateTime] = mapped_column(
    DateTime,default= datetime.utcnow

  )

  user_type = relationship("UserType")
