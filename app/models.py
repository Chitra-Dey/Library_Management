from sqlmodel import Field,SQLModel 
from datetime import datetime, timedelta , timezone
from typing import Optional
from pydantic import EmailStr
from uuid import UUID
import uuid
import enum

class UserRole(str,enum.Enum):
    admin = 'admin'
    student='student'

class User(SQLModel,table=True):
    id :uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    username: str = Field(index=True,primary_key=True) 
    email: EmailStr = Field(index=True)
    hashed_password: str=Field(index=True)
    role: UserRole = Field(default=UserRole.student)

class Borrow(SQLModel,table=True):
    id :int = Field(primary_key=True)
    user_id: str = Field(foreign_key="user.id") 
    book_id :int = Field(foreign_key="book.id")
    borrow_date :datetime = Field(default_factory=datetime.now(timezone.utc))
    due_date:datetime = Field(default_factory=lambda: datetime.now(timezone.utc) + timedelta(days=7))
    return_date:Optional[datetime] = None
    fine:Optional[int] = Field(default=0)

class EnterBook(SQLModel):
    book_name:str = Field(index=True)
    book_author:str=Field(index=True)
    available_count:int
    total_bookcount:int

class Book(EnterBook,table=True):
    id:int = Field(primary_key=True)
    owner_username:str= Field(foreign_key="user.username")

class UpdateBook(EnterBook):
    book_name:str|None=None
    book_author:str|None=None
    available_count:int|None=None
    total_bookcount:int|None=None