import razorpay
from fastapi import HTTPException
from app.core.config import settings

# Razorpay client initialize karna
client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

def create_razorpay_order(amount: float, receipt_id: str) -> dict:
    """
    Razorpay par order create karta hai. 
    Amount ko paise (INR * 100) me convert karna zaroori hai.
    """
    try:
        payment_data = {
            "amount": int(amount * 100), 
            "currency": "INR",
            "receipt": receipt_id,
            "payment_capture": 1 # Auto-capture
        }
        razorpay_order = client.order.create(data=payment_data)
        return razorpay_order
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Razorpay Order Creation Failed: {str(e)}")

def verify_razorpay_signature(razorpay_order_id: str, razorpay_payment_id: str, razorpay_signature: str) -> bool:
    """
    Frontend se aane wale payment data ko verify karta hai ki wo real hai ya fake (hacked).
    """
    try:
        client.utility.verify_payment_signature({
            'razorpay_order_id': razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature': razorpay_signature
        })
        return True
    except razorpay.errors.SignatureVerificationError:
        return False