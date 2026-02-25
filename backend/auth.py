from datetime import datetime, timedelta
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from passlib.context import CryptContext
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import models, scheme
from database import SessionLocal

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

SECRET_KEY = "197b2c37c391bed93fe80344fe73b806947a65e36206e05a1a22fa12702fe9"
ALGORITHM = "HS256"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")  # Added leading slash

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

@router.post("/", status_code=201)
async def create_user(db: db_dependency, create_user_request: scheme.UserCreate):
    new_user = models.Users(
        username=create_user_request.username,
        hashed_password=pwd_context.hash(create_user_request.password)
    )
    db.add(new_user)
    try:
        db.commit()
        db.refresh(new_user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Username already exists")
    return {"username": new_user.username, "id": new_user.id}

@router.post("/token", response_model=scheme.Token)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: db_dependency
):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(
        username=user.username,
        user_id=user.id,
        expires_time=timedelta(minutes=20)
    )
    return {"access_token": access_token, "token_type": "Bearer"}

def authenticate_user(username: str, password: str, db: Session):
    user = db.query(models.Users).filter(models.Users.username == username).first()
    if not user:
        return False
    if not pwd_context.verify(password, user.hashed_password):
        return False
    return user

def create_access_token(username: str, user_id: int, expires_time: timedelta):
    expire = datetime.utcnow() + expires_time
    payload = {
        "sub": username,
        "id": user_id,
        "exp": expire.timestamp()  # convert datetime to unix timestamp for exp claim
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token

async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: db_dependency
):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("id")
        if username is None or user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.query(models.Users).filter(models.Users.id == user_id).first()
    if user is None:
        raise credentials_exception
    return user  # return the user model instance
