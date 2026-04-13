from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import Sessionlocal
from app.models import User
from app.schemas import login_user, create_user
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import timedelta, datetime
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm




SECRET_KEY = "secret123"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30




oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")



router = APIRouter()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")




def db_connect():
    db = Sessionlocal()

    try:
        yield db
    finally:
        db.close()




def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(db_connect)):

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
    
        if email is None:
            raise HTTPException(status_code=401, detail="invalid token")
        
        user = db.query(User).filter(User.email == email).first()
        
        return user
    
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    



def create_access_token(data:dict):
    to_encode = data.copy()

    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt




def hash_password(password:str):

    return pwd_context.hash(password)




def verify_password(plain, hashed):

    return pwd_context.verify(plain, hashed)




@router.post("/register")
def register(user: create_user, db: Session= Depends(db_connect)):

    user_exist = db.query(User).filter(User.email == user.email).first()

    if user_exist:

        raise HTTPException(status_code=400, detail="Email already registered")
    
    new_user = User(email = user.email,
                    password = hash_password(user.password)
                    )
    
    db.add(new_user)
    db.commit()

    return {"message":"User created"}




@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(db_connect)):

    email = form_data.username
    password = form_data.password

    user = db.query(User).filter(User.email == email).first()

    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not verify_password(password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token({"sub": user.email})

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }