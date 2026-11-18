from pydantic import BaseModel

class SmartBox(BaseModel):
    id: str
    name: str
    location: str


class TempLoging(BaseModel):
    username: str
    password: float
