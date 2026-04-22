
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from app.models.product import Product, ProductVariant, Specification, Category
from app.schemas.product_schema import ProductCreate
import uuid
from app.models.product import ProductImage, Product


# --- Create Product with Variants & Specs ---
async def create_new_product(db: AsyncSession, product_in: ProductCreate, seller_id: int):
    # 1) model_dump() use karke main product data nikalna
    product_data = product_in.model_dump(exclude={"variants", "specifications"})
    
    db_product = Product(
        uuid=str(uuid.uuid4()),
        seller_id=seller_id,
        **product_data
    )
    db.add(db_product)
    await db.flush() # ID generate karne ke liye flush kiya

    # 2) Variants add karna (Deep Pydantic logic)
    if product_in.variants:
        for var in product_in.variants:
            db_variant = ProductVariant(
                uuid=str(uuid.uuid4()),
                product_id=db_product.id,
                **var.model_dump()
            )
            db.add(db_variant)

    # 3) Specifications add karna
    if product_in.specifications:
        for spec in product_in.specifications:
            db_spec = Specification(
                uuid=str(uuid.uuid4()),
                product_id=db_product.id,
                **spec.model_dump()
            )
            db.add(db_spec)

    await db.commit()
    await db.refresh(db_product)
    return db_product

# --- Get All Categories (Self-Reference Recursive) ---
async def get_categories_tree(db: AsyncSession):
    result = await db.execute(select(Category).filter(Category.parent_id == None))
    return result.scalars().all()



async def add_image_to_product(db: AsyncSession, product_id: int, image_url: str, is_primary: bool):
    # Check if product exists
    result = await db.execute(select(Product).filter(Product.id == product_id))
    if not result.scalars().first():
        return None

    db_image = ProductImage(
        uuid=str(uuid.uuid4()),
        product_id=product_id,
        image_url=image_url,
        is_primary=is_primary
    )
    db.add(db_image)
    await db.commit()
    await db.refresh(db_image)
    return db_image