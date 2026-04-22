from fastapi import APIRouter, Depends, HTTPException, status, Response, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.db.database import get_db
from app.schemas.user_schema import UserCreate, UserResponse
from app.models.user import User
from app.core.security import get_password_hash, verify_password, create_access_token
import uuid
import asyncio

from app.api.dependencies import get_current_active_admin
from app.crud import crud_admin

router = APIRouter()

# --- 5) BACKGROUND TASK FUNCTION ---
async def send_welcome_email(email: str):
    await asyncio.sleep(2) # Simulating email sending delay (Async)
    print(f"Background Task: Welcome email sent successfully to {email}!")

# --- ASYNC REGISTER ENDPOINT ---
@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(
    user: UserCreate, 
    background_tasks: BackgroundTasks, # Background Task Injection
    db: AsyncSession = Depends(get_db) # Dependency Injection
):
    # Async DB Query
    result = await db.execute(select(User).filter(User.email == user.email))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Email already registered")

    # 2) Pydantic model_dump() usage (Exclude password to hash it separately)
    user_data = user.model_dump(exclude={"password"}) 
    hashed_password = get_password_hash(user.password)
    
    db_user = User(
        uuid=str(uuid.uuid4()),
        password=hashed_password,
        **user_data # Unpacking dumped dictionary
    )
    
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)

    # Trigger background task without holding up the API response
    background_tasks.add_task(send_welcome_email, db_user.email)

    # 3) model_dump_json() example (If you wanted to log the JSON string)
    # print("User Created JSON:", UserResponse.model_validate(db_user).model_dump_json())

    return db_user

# --- ASYNC LOGIN WITH COOKIES ---
@router.post("/login")
async def login(response: Response, form_data: dict, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).filter(User.username == form_data.get("username")))
    user = result.scalars().first()
    
    if not user or not verify_password(form_data.get("password"), user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
        
    access_token = create_access_token(data={"sub": user.username})
    refresh_token = create_access_token(data={"sub": user.username}) # Setup logic for longer expiry

    # Set HttpOnly Cookies (This makes it immune to XSS)
    response.set_cookie(
        key="access_token", value=f"Bearer {access_token}", 
        httponly=True, secure=False, samesite="lax" # secure=True for HTTPS (Production)
    )
    response.set_cookie(
        key="refresh_token", value=refresh_token, 
        httponly=True, secure=False, samesite="lax"
    )
    # CSRF Token setup (Accessible by frontend JS)
    response.set_cookie(
        key="csrf_access_token", value="random_csrf_string_here", 
        httponly=False, secure=False, samesite="lax"
    )

    return {"message": "Login successful, cookies set!"}

# --- 2) PATH & QUERY PARAMETERS EXAMPLE ---
@router.get("/users/{user_id}")
async def get_user_details(
    user_id: int,                   # Path Parameter
    show_wallet: bool = False,      # Query Parameter
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User).filter(User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    data = {"username": user.username, "email": user.email}
    if show_wallet: # Query parameter logic
        data["wallet_balance"] = user.wallet_balance
        
    return data




@router.get("/seller-requests/pending")
async def pending_requests(
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_current_active_admin) # <--- SECURITY GUARD
):
    """Admin dashboard route to view all pending seller requests"""
    requests = await crud_admin.get_pending_seller_requests(db)
    return {"admin": admin_user.username, "pending_requests": requests}

# --- APPROVE SELLER CATEGORY ---
@router.put("/seller-requests/{request_id}/approve")
async def approve_seller(
    request_id: int,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(get_current_active_admin) # <--- SECURITY GUARD
):
    """Admin route to approve a specific seller request"""
    return await crud_admin.approve_seller_category_request(db, request_id)