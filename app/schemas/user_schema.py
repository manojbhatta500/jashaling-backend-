from pydantic import BaseModel


class UserAlreadyExistsResponse(BaseModel):
    status: str
    message: str




class signin_payload(BaseModel):
    email : str
    password: str
    user_type:int    


class Login_payload(BaseModel):
    email: str
    password: str    



    