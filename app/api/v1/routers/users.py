from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user_schema import UserResponse
from app.models.user import User
from app.api.dependencies import get_current_user, get_current_active_admin
from app.db.database import get_db

router = APIRouter()

# --- GET CURRENT USER PROFILE ---
@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_user)):
    """
    Kyunki humne Depends(get_current_user) lagaya hai, 
    FastAPI automatically cookie check karega, token decode karega,
    aur current_user variable me direct User object pass kar dega!
    """
    return current_user


# --- ADMIN ONLY ROUTE ---
@router.get("/all-users")
async def get_all_users(
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_current_active_admin) # Sirf admin access kar sakta hai
):
    """
    Yeh route sirf tab chalega jab token valid ho AUR user admin ho.
    """
    from sqlalchemy.future import select
    result = await db.execute(select(User))
    users = result.scalars().all()
    
    # model_dump_json() ka use karte hue debugging ya custom response bhejna
    # return [UserResponse.model_validate(u).model_dump() for u in users]
    
    return {"admin_name": admin_user.username, "total_users": len(users)}