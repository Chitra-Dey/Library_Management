from fastapi import Depends,HTTPException, status,APIRouter
from fastapi.security import OAuth2PasswordBearer,HTTPBearer
from sqlalchemy.orm import Session
from database import get_db
from schemas import TokenData , UserinDB,UserIn,Token,EnterBook,UpdateBook
from models import Book
from datetime import timedelta
from jose import JWTError , jwt
from routers.users import get_current_user,require_admin
from sqlmodel import select
from typing import List
import uuid
EXPIRE=20
router = APIRouter()

@router.post("/Enter_Book", response_model=Book)
def Enter_Book(
    task: EnterBook,
    current_user: UserinDB = Depends(require_admin), session: Session = Depends(get_db)):
    print(task)
    new_book = Book(
        book_name=task.book_name,
        book_author=task.book_author,
        available_count=task.available_count,
        total_bookcount=task.total_bookcount,
        owner_username=current_user.username  
    )
    session.add(new_book)
    session.commit()
    session.refresh(new_book)
    return new_book

@router.get("/show_book", response_model=List[Book])
def show_task(
    current_user: UserinDB = Depends(get_current_user),session: Session = Depends(get_db)):
    Books = session.exec(select(Book)).all()
    return Books

@router.delete("/delete_book/{id}",response_model=Book,status_code=status.HTTP_201_CREATED)
def delete_task(id:int,current_user:UserinDB=Depends(require_admin),session:Session=Depends(get_db)):
    task = session.get(Book, id)
    if not task:
        raise HTTPException(status_code=404, detail='task not found')
    session.delete(task)
    session.commit()
    return task


@router.put('/update_book/{id}',response_model=Book)
def update_book(id:int,task_data:UpdateBook,current_user:UserinDB=Depends(require_admin),session:Session=Depends(get_db)):
    task=session.get(Book,id)

    if not task:
        raise HTTPException(status_code=404, detail="Not found")
    if task_data.book_name is not None:
        task.book_name=task_data.book_name
    if task_data.book_author is not None:
        task.book_author=task_data.book_author
    if task_data.available_count is not None:
        task.available_count=task_data.available_count
    if task_data.total_bookcount is not None:
        task.total_bookcount=task_data.total_bookcount
    session.add(task)
    session.commit()
    session.refresh(task)
    return task
    
    