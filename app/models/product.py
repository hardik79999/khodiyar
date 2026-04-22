from sqlalchemy import Column, Integer, String, Float, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base

class Category(Base):
    __tablename__ = 'categories'
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    icon = Column(String(10), nullable=True)
    parent_id = Column(Integer, ForeignKey('categories.id'), nullable=True)
    
    subcategories = relationship('Category', back_populates='parent_category')
    parent_category = relationship('Category', back_populates='subcategories', remote_side=[id])
    products = relationship('Product', back_populates='category')

class SellerCategory(Base):
    __tablename__ = 'seller_categories'
    seller_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    category_id = Column(Integer, ForeignKey('categories.id'), nullable=False)
    is_approved = Column(Boolean, default=False)

class Product(Base):
    __tablename__ = 'products'
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0)
    category_id = Column(Integer, ForeignKey('categories.id'), nullable=False)
    seller_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    category = relationship('Category', back_populates='products')
    seller_user = relationship('User', back_populates='products')
    images = relationship('ProductImage', back_populates='product', cascade="all, delete-orphan")
    specifications = relationship('Specification', back_populates='product', cascade="all, delete-orphan")
    reviews = relationship('Review', back_populates='product')
    variants = relationship('ProductVariant', back_populates='product', cascade="all, delete-orphan", order_by='ProductVariant.id')

class ProductImage(Base):
    __tablename__ = 'product_images'
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    variant_id = Column(Integer, ForeignKey('product_variants.id'), nullable=True)
    image_url = Column(String(255), nullable=False)
    is_primary = Column(Boolean, default=False)
    sort_order = Column(Integer, default=0, nullable=False)
    
    product = relationship('Product', back_populates='images')
    variant = relationship('ProductVariant', back_populates='images')

class ProductVariant(Base):
    __tablename__ = 'product_variants'
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    variant_name = Column(String(120), nullable=True)
    sku_code = Column(String(80), nullable=True, index=True)
    color_name = Column(String(80), nullable=True)
    color_code = Column(String(10), nullable=True)
    size = Column(String(40), nullable=True)
    additional_price = Column(Float, default=0.0, nullable=False)
    stock_quantity = Column(Integer, default=0, nullable=False)
    
    product = relationship('Product', back_populates='variants')
    images = relationship('ProductImage', back_populates='variant')

class Specification(Base):
    __tablename__ = 'specifications'
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    spec_key = Column(String(100), nullable=False)
    spec_value = Column(Text, nullable=False)
    
    product = relationship('Product', back_populates='specifications')