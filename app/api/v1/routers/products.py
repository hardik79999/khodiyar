from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.api.dependencies import get_current_user
from app.schemas.product_schema import ProductCreate, ProductResponse
from app.crud import crud_product
from app.models.user import User

from fastapi import File, UploadFile, Form # Ye naye imports hain
from app.services.storage import save_product_image

router = APIRouter()

@router.post("/", response_model=ProductResponse)
async def add_product(
    product_in: ProductCreate, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # RBAC: Sirf Seller (role_id=2) ya Admin (role_id=1) hi add kar sakta hai
    if current_user.role_id not in [1, 2]:
        raise HTTPException(status_code=403, detail="Only sellers can upload products")
    
    return await crud_product.create_new_product(db, product_in, current_user.id)

@router.get("/")
async def list_products(
    category_id: int = Query(None), # Query Parameter
    min_price: float = Query(0),
    max_price: float = Query(100000),
    db: AsyncSession = Depends(get_db)
):
    # Yahan async search logic aayega
    pass


@router.post("/{product_id}/upload-image")
async def upload_image(
    product_id: int,
    file: UploadFile = File(...),              # File input
    is_primary: bool = Form(False),            # Form data input
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Endpoint for sellers to upload product images"""
    
    # 1. Product Security: Kya yeh product isi seller ka hai? (Security best practice)
    # Note: Aapko crud function me check lagana hoga ki Product ka seller_id == current_user.id ho
    
    # 2. File ko disk/cloud par save karna
    image_url = await save_product_image(file)
    
    # 3. URL ko database me map karna
    saved_image = await crud_product.add_image_to_product(
        db=db, 
        product_id=product_id, 
        image_url=image_url, 
        is_primary=is_primary
    )
    
    if not saved_image:
        raise HTTPException(status_code=404, detail="Product not found")

    return {"message": "Image uploaded successfully", "image_url": image_url}