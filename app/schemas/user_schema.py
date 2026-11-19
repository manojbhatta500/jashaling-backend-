from pydantic import BaseModel


class UserAlreadyExistsResponse:
    status: str
    message: str




class signin_payload(BaseModel):
    email : str
    password: str
    user_type:int    



    