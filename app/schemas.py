from pydantic import BaseModel
from typing import Optional
from sqlmodel import Field
from models import UserRole ,EnterBook,UpdateBook
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
   
class UserIn(BaseModel):
    username: str
    email: str
    password: str
    role: Optional[UserRole] = UserRole.student  

class UserinDB(BaseModel):
    username: str
    email: str
    role: UserRole
    class Config:
      from_attributes = True

    