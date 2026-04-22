import enum

class OrderStatus(enum.Enum):
    pending = 'pending'
    processing = 'processing'
    shipped = 'shipped'
    delivered = 'delivered'
    cancelled = 'cancelled'

class PaymentStatus(enum.Enum):
    pending = 'pending'
    completed = 'completed'
    failed = 'failed'
    refunded = 'refunded'

class PaymentMethod(enum.Enum):
    cod = 'cod'
    card = 'card'
    upi = 'upi'
    netbanking = 'netbanking'

class OTPAction(enum.Enum):
    verification = 'verification'
    password_reset = 'password_reset'

class WalletTransactionType(enum.Enum):
    CREDIT = 'CREDIT'
    DEBIT = 'DEBIT'

class ReturnStatus(enum.Enum):
    pending = 'pending'
    approved = 'approved'
    rejected = 'rejected'
    refunded = 'refunded'

class ReturnReason(enum.Enum):
    defective = 'defective'
    wrong_item = 'wrong_item'
    wrong_size = 'wrong_size'
    not_as_described = 'not_as_described'
    changed_mind = 'changed_mind'
    damaged_shipping = 'damaged_shipping'
    other = 'other'
