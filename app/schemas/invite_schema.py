from pydantic import BaseModel, EmailStr


class create_invite_payload(BaseModel):
    email: EmailStr
    user_type_id: int


class verify_invite_payload(BaseModel):
    email: EmailStr
    code: str


class accept_invite_payload(BaseModel):
    email: EmailStr
    code: str
    password: str
