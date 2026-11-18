from pydantic import BaseModel


class UserTypeCreate(BaseModel):
    name : str
    desc : str



