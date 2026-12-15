from pydantic import BaseModel


class Login_payload(BaseModel):
    email: str
    password: str    



    