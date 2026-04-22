from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.db.database import get_db
from app.api.dependencies import get_current_user
from app.core.config import settings
from app.models.user import User
from app.models.order import Order, Payment
from app.services.payment import create_razorpay_order, verify_razorpay_signature
from app.schemas.order_schema import PaymentVerification
import uuid

router = APIRouter()

# --- STEP 1: CREATE ORDER ---
@router.post("/checkout/initiate")
async def initiate_checkout(
    address_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Total amount calculate karna (Cart item query karke)
    # Filhal example ke liye 2500 INR le rahe hain
    total_amount = 2500.00 
    
    # 2. Database me 'pending' order create karna
    order_uuid = str(uuid.uuid4())
    new_order = Order(
        uuid=order_uuid,
        user_id=current_user.id,
        address_id=address_id,
        total_amount=total_amount,
        status="pending"
    )
    db.add(new_order)
    await db.flush() # Flush kiya taaki ID generate ho jaye
    
    # 3. Razorpay Server par order banayenge
    rzp_order = create_razorpay_order(amount=total_amount, receipt_id=order_uuid)
    
    await db.commit()
    
    # Frontend ko Razorpay order ID bhejna zaroori hai
    return {
        "order_uuid": order_uuid,
        "razorpay_order_id": rzp_order['id'],
        "amount": total_amount,
        "currency": "INR",
        "key_id": settings.RAZORPAY_KEY_ID # Frontend checkout form ke liye
    }

# --- STEP 2: VERIFY PAYMENT ---
@router.post("/checkout/verify")
async def verify_payment(
    payment_data: PaymentVerification,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Signature verify karna (Security check)
    is_valid = verify_razorpay_signature(
        payment_data.razorpay_order_id,
        payment_data.razorpay_payment_id,
        payment_data.razorpay_signature
    )
    
    if not is_valid:
        raise HTTPException(status_code=400, detail="Invalid Payment Signature. Possible fraud attempt.")
        
    # 2. Database se apna order fetch karna
    result = await db.execute(select(Order).filter(Order.uuid == payment_data.order_uuid))
    order = result.scalars().first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
        
    # 3. Database me records update karna
    order.status = "processing" # Pending se processing me daal diya
    order.payment_method = "razorpay"
    
    new_payment = Payment(
        uuid=str(uuid.uuid4()),
        order_id=order.id,
        user_id=current_user.id,
        transaction_id=payment_data.razorpay_payment_id,
        payment_method="online",
        amount=order.total_amount,
        status="success"
    )
    db.add(new_payment)
    await db.commit()
    
    return {"message": "Payment successful and verified", "order_status": "processing"}