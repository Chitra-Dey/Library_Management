from fastapi import FastAPI
from database import create_db_and_tables
from routers import users, books, borrow
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield
app = FastAPI(lifespan=lifespan)


app.include_router(users.router, prefix="/auth", tags=["Auth"])
app.include_router(books.router, prefix="/books",tags=["Books"])
app.include_router(borrow.router,prefix="/borrow",tags=["Borrow"])