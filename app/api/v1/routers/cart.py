from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import datetime

from app.db.database import get_db
from app.api.dependencies import get_current_user
from app.models.user import User
from app.models.interaction import Coupon
from app.crud import crud_cart

router = APIRouter()

# --- ADD TO CART ---
@router.post("/add")
async def add_to_cart(
    product_id: int,
    quantity: int = 1,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Customer endpoint to add a product to their cart"""
    return await crud_cart.add_item_to_cart(db, current_user.id, product_id, quantity)

# --- VIEW CART ---
@router.get("/")
async def view_cart(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """View all items in cart and subtotal"""
    return await crud_cart.get_user_cart(db, current_user.id)

# --- APPLY COUPON LOGIC ---
@router.post("/apply-coupon")
async def apply_coupon(
    coupon_code: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Validates coupon against cart total and expiry date"""
    
    # 1. Cart total nikalo
    cart_data = await crud_cart.get_user_cart(db, current_user.id)
    cart_total = cart_data["cart_total"]
    
    if cart_total == 0:
        raise HTTPException(status_code=400, detail="Cart is empty")

    # 2. Coupon DB se dhundho
    result = await db.execute(select(Coupon).filter(Coupon.code == coupon_code.upper()))
    coupon = result.scalars().first()
    
    # 3. Validation Checks
    if not coupon:
        raise HTTPException(status_code=404, detail="Invalid coupon code")
        
    if coupon.expiry_date < datetime.datetime.utcnow():
        raise HTTPException(status_code=400, detail="Coupon has expired")
        
    if coupon.current_uses >= coupon.max_uses:
        raise HTTPException(status_code=400, detail="Coupon usage limit reached")
        
    if cart_total < coupon.min_cart_value:
        raise HTTPException(status_code=400, detail=f"Minimum cart value of {coupon.min_cart_value} required")
        
    # 4. Calculate Discount
    discount_amount = 0.0
    if coupon.discount_type == "percentage":
        discount_amount = (cart_total * coupon.discount_value) / 100
        # Check max discount limit
        if discount_amount > coupon.max_discount_amount:
            discount_amount = coupon.max_discount_amount
    else: # flat discount
        discount_amount = coupon.discount_value
        
    final_amount = cart_total - discount_amount
    
    return {
        "cart_total": cart_total,
        "discount_applied": discount_amount,
        "final_amount_to_pay": final_amount,
        "coupon_code": coupon.code
    }