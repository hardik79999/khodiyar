from fastapi import Depends, HTTPException, status, Request
from jose import jwt, JWTError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.db.database import get_db
from app.core.config import settings
from app.models.user import User

# Yeh function Request me se token extract karega
async def get_token_from_cookie(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated. Token missing in cookies."
        )
    # "Bearer token_string" me se sirf "token_string" nikalna
    return token.replace("Bearer ", "") if token.startswith("Bearer ") else token


# Yeh main Dependency hai jo hum baaki APIs me use karenge
async def get_current_user(
    token: str = Depends(get_token_from_cookie), 
    db: AsyncSession = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Token decode karna
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    # Database se async query karke user nikalna
    result = await db.execute(select(User).filter(User.username == username))
    user = result.scalars().first()
    
    if user is None:
        raise credentials_exception
        
    return user


# Role-based access control (RBAC) ke liye dependency
async def get_current_active_admin(current_user: User = Depends(get_current_user)):
    # Assuming role_id 1 is Admin
    if current_user.role_id != 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="You don't have enough privileges (Admin only)"
        )
    return current_user