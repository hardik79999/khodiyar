from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
from app.db.base import Base
from app.models.enums import OrderStatus, PaymentStatus, PaymentMethod, ReturnStatus, ReturnReason

class Order(Base):
    __tablename__ = 'orders'
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    address_id = Column(Integer, ForeignKey('addresses.id'), nullable=False)
    total_amount = Column(Float, nullable=False)
    payment_method = Column(Enum(PaymentMethod), nullable=True)
    status = Column(Enum(OrderStatus), default=OrderStatus.pending)
    coupon_code = Column(String(50), nullable=True)
    discount_amount = Column(Float, default=0.0, nullable=False)
    wallet_used = Column(Float, default=0.0, nullable=False)
    delivered_at = Column(DateTime, nullable=True)
    
    customer = relationship('User', back_populates='orders')
    items = relationship('OrderItem', back_populates='order', cascade="all, delete-orphan")
    tracking = relationship('OrderTracking', back_populates='order', cascade="all, delete-orphan")
    payment = relationship('Payment', back_populates='order', uselist=False)
    invoice = relationship('Invoice', back_populates='order', uselist=False)
    returns = relationship('OrderReturn', back_populates='order')
    otps = relationship('Otp', back_populates='order')
    wallet_transactions = relationship('WalletTransaction', back_populates='order')

class OrderItem(Base):
    __tablename__ = 'order_items'
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    quantity = Column(Integer, nullable=False)
    price_at_purchase = Column(Float, nullable=False)
    
    order = relationship('Order', back_populates='items')
    product = relationship('Product')

class Payment(Base):
    __tablename__ = 'payments'
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False, unique=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    transaction_id = Column(String(100), unique=True, nullable=True)
    payment_method = Column(Enum(PaymentMethod), nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(Enum(PaymentStatus), default=PaymentStatus.pending)
    
    order = relationship('Order', back_populates='payment')

class Invoice(Base):
    __tablename__ = 'invoices'
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False, unique=True)
    invoice_number = Column(String(50), unique=True, nullable=False)
    pdf_url = Column(String(255), nullable=True)
    
    order = relationship('Order', back_populates='invoice')

class OrderTracking(Base):
    __tablename__ = 'order_tracking'
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    status = Column(Enum(OrderStatus), nullable=False)
    message = Column(String(255), nullable=True)
    
    order = relationship('Order', back_populates='tracking')

class OrderReturn(Base):
    __tablename__ = 'order_returns'
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    reason = Column(Enum(ReturnReason), nullable=False)
    customer_comments = Column(Text, nullable=True)
    status = Column(Enum(ReturnStatus), default=ReturnStatus.pending, nullable=False)
    image_urls = Column(Text, nullable=True)
    admin_notes = Column(Text, nullable=True)
    refund_method = Column(String(20), nullable=True)
    refund_amount = Column(Float, nullable=True)
    razorpay_refund_id = Column(String(100), nullable=True)
    
    order = relationship('Order', back_populates='returns')
    customer = relationship('User')