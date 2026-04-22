from pydantic import BaseModel, Field
from typing import Optional, List

class SpecificationBase(BaseModel):
    spec_key: str = Field(..., min_length=1, max_length=100)
    spec_value: str = Field(..., min_length=1)

class SpecificationCreate(SpecificationBase):
    pass

class ProductVariantBase(BaseModel):
    variant_name: str = Field(..., min_length=1, max_length=100)
    sku_code: str = Field(..., min_length=3, max_length=100)
    color_name: Optional[str] = Field(None, max_length=50)
    color_code: Optional[str] = Field(None, max_length=20)
    size: Optional[str] = Field(None, max_length=20)
    additional_price: float = Field(0.0, ge=0)
    stock_quantity: int = Field(0, ge=0)

class ProductVariantCreate(ProductVariantBase):
    pass

class ProductBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    description: str = Field(..., min_length=10)
    price: float = Field(..., gt=0, description="Price must be strictly positive")
    stock: int = Field(..., ge=0, description="Stock cannot be negative")
    category_id: int = Field(..., gt=0)

class ProductCreate(ProductBase):
    variants: Optional[List[ProductVariantCreate]] = []
    specifications: Optional[List[SpecificationCreate]] = []

class ProductResponse(ProductBase):
    id: int
    uuid: str
    seller_id: int

    class Config:
        from_attributes = True
