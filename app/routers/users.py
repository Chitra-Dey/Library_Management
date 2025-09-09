from fastapi import Depends,HTTPException, status,APIRouter
from fastapi.security import OAuth2PasswordBearer, HTTPBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from database import get_db
from schemas import TokenData , UserinDB,UserIn,Token
from security import SECRET_KEY,ALGORITHM,pwd_context,hash_password,OAuth2PasswordBearer,create_token
from models import User,UserRole
from datetime import timedelta
from jose import JWTError , jwt

EXPIRE=20
router = APIRouter()
security=HTTPBearer()
oauth2=OAuth2PasswordBearer(tokenUrl='auth/login')

def get_user(db:Session,username:str):
    return db.query(User).filter(User.username==username).first()

def get_current_user(token: str = Depends(oauth2), session: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:  
        raise credentials_exception

    user = session.query(User).filter(User.username == token_data.username).first()
    if user is None:
        raise credentials_exception

    return user  

def verify_password(plain_password,hashed_password):
    return pwd_context.verify(plain_password,hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

@router.post("/register", response_model=UserinDB) 
def register(user_in:UserIn,session:Session=Depends(get_db)):
    db_user=get_user(session,username=user_in.username)
    if db_user:
        raise HTTPException(status_code=400,detail="username already registered")
    db_user=session.query(User).filter(User.email == user_in.email).first()
    if db_user:
        raise HTTPException(status_code=400,detail='email already registered')
    hashed_password = hash_password(user_in.password)
    db_user = User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=hashed_password,
        role= user_in.role
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

@router.post("/login",response_model=Token)
def login_for_access_token(
    form_data:OAuth2PasswordRequestForm=Depends(),session:Session=Depends(get_db),) -> Token:
    user = get_user(session,username=form_data.username)

    if not user or not pwd_context.verify(form_data.password,user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=EXPIRE)
    access_token = create_token(
        data={"sub": user.username}, expire=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")

@router.get('/conversation')
def read_conversation( current_user:UserinDB=Depends(get_current_user)):
    return current_user.username,current_user.role

def require_admin(user:User = Depends(get_current_user)):
    if user.role == 'admin':
        return user
    raise HTTPException(status_code = 403,detail = "Admins only")
def require_student(user:User = Depends(get_current_user)):
    if user.role == UserRole.student:
        return user
    raise HTTPException(status_code=403,detail = "Students only")