from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer
from datetime import datetime,timedelta,timezone
import jwt
from jose import JWTError, jwt

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

def hash_password(password):
    return pwd_context.hash(password)

def create_token(data:dict,expire:timedelta|None=None):
    to_encode=data.copy()
    if expire:
        expiree=datetime.now(timezone.utc)+expire
    else:
        expiree=datetime.now(timezone.utc)+timedelta(minutes=5)
    to_encode.update({"exp":expiree})
    encoded_jwt=jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
    return encoded_jwt

