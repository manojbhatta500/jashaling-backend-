from app.db import Base
from datetime import datetime
from sqlalchemy import String ,ForeignKey ,DateTime ,Boolean
from sqlalchemy.orm import Mapped, mapped_column ,relationship


class Invite(Base):
  __tablename__ = "invites"

  id : Mapped[int] = mapped_column(primary_key=True,autoincrement=True)
  email : Mapped[str] = mapped_column(String(255),nullable=False,index=True)
  code_hash : Mapped[str] = mapped_column(String(300),nullable=False)
  user_type_id : Mapped[int] = mapped_column(
    ForeignKey("user_type.id"),nullable=False
  )
  invited_by_id : Mapped[int] = mapped_column(
    ForeignKey("users.id"),nullable=False
  )
  is_used : Mapped[bool] = mapped_column(Boolean,default=False,nullable=False)
  expires_at : Mapped[datetime] = mapped_column(DateTime,nullable=False)
  created_at : Mapped[datetime] = mapped_column(
    DateTime,default= datetime.utcnow
  )

  user_type = relationship("UserType")
