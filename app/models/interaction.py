from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base

class Coupon(Base):
    __tablename__ = 'coupons'
    code = Column(String(50), unique=True, nullable=False)
    discount_type = Column(String(10), nullable=False) 
    discount_value = Column(Float, nullable=False)
    min_cart_value = Column(Float, default=0.0, nullable=False)
    max_discount_amount = Column(Float, nullable=True)
    expiry_date = Column(DateTime, nullable=False)
    max_uses = Column(Integer, nullable=True)
    current_uses = Column(Integer, default=0, nullable=False)
    seller_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    discount_percentage = Column(Float, nullable=True)
    discount_flat = Column(Float, nullable=True)
    
    seller = relationship('User', back_populates='coupons')

class CartItem(Base):
    __tablename__ = 'cart_items'
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    quantity = Column(Integer, default=1, nullable=False)
    recovery_email_sent = Column(Boolean, default=False, nullable=False)
    
    product = relationship('Product')

class Wishlist(Base):
    __tablename__ = 'wishlists'
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)

class Review(Base):
    __tablename__ = 'reviews'
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    rating = Column(Integer, nullable=False)
    comment = Column(Text, nullable=True)
    image_url = Column(String(255), nullable=True)
    
    reviewer = relationship('User')
    images = relationship('ReviewImage', back_populates='review', cascade='all, delete-orphan')
    product = relationship('Product', back_populates='reviews')

class ReviewImage(Base):
    __tablename__ = 'review_images'
    review_id = Column(Integer, ForeignKey('reviews.id'), nullable=False)
    image_url = Column(String(255), nullable=False)
    sort_order = Column(Integer, default=0, nullable=False)
    
    review = relationship('Review', back_populates='images')

class ChatMessage(Base):
    __tablename__ = 'chat_messages'
    sender_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    receiver_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=True)
    room_id = Column(String(100), nullable=False, index=True)
    text = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False, nullable=False)
    
    sender = relationship('User', foreign_keys=[sender_id])
    receiver = relationship('User', foreign_keys=[receiver_id])
    product = relationship('Product', foreign_keys=[product_id])