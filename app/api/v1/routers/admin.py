from fastapi import APIRouter, Depends
from app.api.dependencies import get_current_active_admin
from app.models.user import User

router = APIRouter()

@router.get("/dashboard")
async def get_admin_dashboard(current_admin: User = Depends(get_current_active_admin)):
    """
    Admin dashboard endpoint. Only accessible by users with role_id = 1.
    """
    return {
        "message": f"Welcome to the admin dashboard, {current_admin.username}!",
        "admin_status": "Active"
    }
