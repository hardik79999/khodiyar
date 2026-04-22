from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi import HTTPException

from app.models.product import SellerCategory
from app.models.user import User

async def approve_seller_category_request(db: AsyncSession, request_id: int):
    # Request dhundho
    result = await db.execute(select(SellerCategory).filter(SellerCategory.id == request_id))
    seller_request = result.scalars().first()
    
    if not seller_request:
        raise HTTPException(status_code=404, detail="Seller category request not found")
        
    if seller_request.is_approved:
        raise HTTPException(status_code=400, detail="Request is already approved")
        
    # Approve kardo
    seller_request.is_approved = True
    await db.commit()
    await db.refresh(seller_request)
    
    return {"message": "Seller category approved successfully", "request_id": request_id}

async def get_pending_seller_requests(db: AsyncSession):
    # Saari pending requests nikalna
    result = await db.execute(select(SellerCategory).filter(SellerCategory.is_approved == False))
    return result.scalars().all()