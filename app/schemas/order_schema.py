from pydantic import BaseModel, Field

class PaymentVerification(BaseModel):
    razorpay_order_id: str = Field(..., min_length=1, description="Razorpay generated order ID")
    razorpay_payment_id: str = Field(..., min_length=1, description="Razorpay generated payment ID")
    razorpay_signature: str = Field(..., min_length=1, description="Razorpay signature for verification")
    order_uuid: str = Field(..., min_length=36, max_length=36, description="Our internal system's order UUID")