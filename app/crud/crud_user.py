from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user_schema import UserCreate
from app.core.security import get_password_hash
import uuid

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()

def create_user(db: Session, user: UserCreate):
    # Password ko hash karna zaroori hai
    hashed_password = get_password_hash(user.password)
    
    # SQLAlchemy Model ka instance banana
    db_user = User(
        uuid=str(uuid.uuid4()), # Unique ID generate karna
        username=user.username,
        email=user.email,
        phone=user.phone,
        password=hashed_password,
        role_id=user.role_id
    )
    
    # Database me save karna
    db.add(db_user)
    db.commit()
    db.refresh(db_user) # ID aur default values fetch karne ke liye
    
    return db_user