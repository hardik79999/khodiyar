from sqlalchemy import Column, Integer, String, Boolean, Float, ForeignKey, Enum, DateTime
from sqlalchemy.orm import relationship
from app.db.base import Base
from app.models.enums import OTPAction, WalletTransactionType
from datetime import datetime, timedelta

class Role(Base):
    __tablename__ = 'roles'
    role_name = Column(String(50), nullable=False, unique=True)
    
    users = relationship('User', back_populates='role')

class User(Base):
    __tablename__ = 'users'
    username = Column(String(80), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=True)
    phone = Column(String(15), unique=True, nullable=True)
    role_id = Column(Integer, ForeignKey('roles.id'), nullable=False)
    is_verified = Column(Boolean, default=False)
    profile_photo = Column(String(255), nullable=True)
    google_id = Column(String(100), unique=True, nullable=True)
    wallet_balance = Column(Float, default=0.0, nullable=False)

    role = relationship('Role', back_populates='users')
    addresses = relationship('Address', back_populates='user')
    otps = relationship('Otp', back_populates='user')
    orders = relationship('Order', back_populates='customer')
    products = relationship('Product', back_populates='seller_user')
    wallet_transactions = relationship('WalletTransaction', back_populates='user')
    coupons = relationship('Coupon', back_populates='seller')

class Otp(Base):
    __tablename__ = 'otps'
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=True)
    otp_code = Column(String(10), nullable=False)
    action = Column(Enum(OTPAction), default=OTPAction.verification)
    is_used = Column(Boolean, default=False)
    expires_at = Column(DateTime, default=lambda: datetime.utcnow() + timedelta(minutes=10))

    user = relationship('User', back_populates='otps')

class Address(Base):
    __tablename__ = 'addresses'
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    full_name = Column(String(100), nullable=False)
    phone_number = Column(String(20), nullable=False)
    street = Column(String(255), nullable=False)
    city = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    pincode = Column(String(20), nullable=False)
    is_default = Column(Boolean, default=False)

    user = relationship('User', back_populates='addresses')

class WalletTransaction(Base):
    __tablename__ = 'wallet_transactions'
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    amount = Column(Float, nullable=False)
    transaction_type = Column(Enum(WalletTransactionType), nullable=False)
    description = Column(String(255), nullable=False)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=True)

    user = relationship('User', back_populates='wallet_transactions')