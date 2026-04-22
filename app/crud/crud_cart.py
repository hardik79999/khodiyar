from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi import HTTPException

from app.models.interaction import CartItem, Coupon
from app.models.product import Product
import uuid

# --- ADD TO CART LOGIC ---
async def add_item_to_cart(db: AsyncSession, user_id: int, product_id: int, quantity: int):
    # 1. Check if product exists and has enough stock
    result = await db.execute(select(Product).filter(Product.id == product_id))
    product = result.scalars().first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.stock < quantity:
        raise HTTPException(status_code=400, detail=f"Only {product.stock} items left in stock")

    # 2. Check if item already in cart
    cart_query = await db.execute(
        select(CartItem).filter(CartItem.user_id == user_id, CartItem.product_id == product_id)
    )
    existing_item = cart_query.scalars().first()

    if existing_item:
        # Update quantity if already exists
        new_quantity = existing_item.quantity + quantity
        if product.stock < new_quantity:
            raise HTTPException(status_code=400, detail="Not enough stock for this quantity update")
        existing_item.quantity = new_quantity
    else:
        # Add new item
        new_cart_item = CartItem(
            uuid=str(uuid.uuid4()),
            user_id=user_id,
            product_id=product_id,
            quantity=quantity
        )
        db.add(new_cart_item)

    await db.commit()
    return {"message": "Item added to cart successfully"}

# --- VIEW CART & CALCULATE TOTAL ---
async def get_user_cart(db: AsyncSession, user_id: int):
    # Fetch cart items with related product info
    # Note: In real production, you'd use selectinload to join Product table efficiently
    result = await db.execute(select(CartItem).filter(CartItem.user_id == user_id))
    cart_items = result.scalars().all()
    
    total_amount = 0.0
    items_list = []
    
    for item in cart_items:
        # Fetching product price (Simplified for example)
        prod_result = await db.execute(select(Product).filter(Product.id == item.product_id))
        product = prod_result.scalars().first()
        
        if product:
            item_total = product.price * item.quantity
            total_amount += item_total
            items_list.append({
                "product_id": product.id,
                "name": product.name,
                "price": product.price,
                "quantity": item.quantity,
                "item_total": item_total
            })
            
    return {"items": items_list, "cart_total": total_amount}