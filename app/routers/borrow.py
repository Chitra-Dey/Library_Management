from fastapi import Depends,HTTPException, status,APIRouter
from fastapi.security import OAuth2PasswordBearer,HTTPBearer
from sqlalchemy.orm import Session
from database import get_db
from schemas import TokenData , UserinDB,UserIn,Token,EnterBook,UpdateBook
from models import Borrow,Book
from datetime import timedelta,datetime,timezone
from jose import JWTError , jwt
from routers.users import get_current_user,require_student
from sqlmodel import select
from typing import List

router = APIRouter()

@router.get("/show/me", response_model=List[Borrow])
def show_borrowed_books(current_user: UserinDB = Depends(get_current_user), session: Session = Depends(get_db)):
    books = session.exec(select(Borrow).where(Borrow.user_id == str(current_user.id))).all()
    return books

@router.post("/borrow_book",response_model=Borrow)
def borrow_book(book_id: int, session: Session = Depends(get_db), current_user: UserinDB = Depends(require_student)):
    # Check borrow limit
    user_borrowed = session.exec(
        select(Borrow).where(Borrow.user_id == str(current_user.id), Borrow.return_date == None)
    ).all()
 
    if len(user_borrowed) >= 3:
       raise HTTPException(status_code=400, detail="You have already borrowed 3 books. Return one to borrow more.")
 
    # Check if book exists
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    # Check availability
    if book.available_count < 1:
        raise HTTPException(status_code=400, detail="Book is not available right now")

    # Create borrow record
    borrow = Borrow(
        user_id=str(current_user.id),
        book_id=book_id,
        borrow_date=datetime.now(timezone.utc),
        due_date=datetime.now(timezone.utc) + timedelta(days=7),
        fine=0
    )
    book.available_count -= 1  # update availability
    session.add(borrow)
    session.add(book)
    session.commit()
    session.refresh(borrow)
    return borrow

@router.post("/return",response_model=Borrow)
def return_book(borrow_id: int, session: Session = Depends(get_db), current_user: UserinDB = Depends(require_student)):
    borrow = session.get(Borrow, borrow_id)
    
    if not borrow:
        raise HTTPException(status_code=404, detail="Borrow record not found")
    
    if borrow.return_date is not None:
        raise HTTPException(status_code=400, detail="Book already returned")

    if str(borrow.user_id) != str(current_user.id):
        raise HTTPException(status_code=403, detail="Not allowed")

    # Set return date
    now = datetime.now(timezone.utc)
    borrow.return_date = now

    # Calculate fine if late
   
    if now > borrow.due_date.replace(tzinfo=timezone.utc): 
    # if now > borrow.due_date:
        days_late = (now - borrow.due_date).days
        borrow.fine = 50 * days_late

    # Update book availability
    book = session.get(Book, borrow.book_id)
    if book:
        book.available_count += 1

    session.add(borrow)
    session.add(book)
    session.commit()
    session.refresh(borrow)
    return borrow