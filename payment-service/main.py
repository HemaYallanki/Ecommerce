
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from uuid import uuid4

app = FastAPI(title="E-commerce Payment Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Temporary in-memory payment storage
payments = []


# Payment request model
class Payment(BaseModel):
    id: int
    order_id: int
    amount: float
    payment_method: str


# Home endpoint
@app.get("/")
def home():
    return {"message": "Payment Service is running"}


# Create payment
@app.post("/payments")
def create_payment(payment: Payment):

    # Validate amount
    if payment.amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid payment amount"
        )

    # Validate payment method
    allowed_methods = ["card", "upi", "netbanking"]

    if payment.payment_method.lower() not in allowed_methods:
        raise HTTPException(
            status_code=400,
            detail="Invalid payment method"
        )

    # Check duplicate payment ID
    if any(p["id"] == payment.id for p in payments):
        raise HTTPException(
            status_code=409,
            detail="Payment already exists"
        )

    # Simulate payment processing
    payment_data = payment.model_dump()

    payment_data["payment_reference"] = str(uuid4())
    payment_data["status"] = "success"
    payment_data["created_at"] = datetime.now().isoformat()

    payments.append(payment_data)

    return {
        "message": "Payment processed successfully",
        "payment": payment_data
    }


# Get all payments
@app.get("/payments")
def get_payments():
    return payments


# Get payment by ID
@app.get("/payments/{payment_id}")
def get_payment(payment_id: int):

    for payment in payments:
        if payment["id"] == payment_id:
            return payment

    raise HTTPException(
        status_code=404,
        detail="Payment not found"
    )


# Get payment by order ID
@app.get("/payments/order/{order_id}")
def get_payment_by_order(order_id: int):

    for payment in payments:
        if payment["order_id"] == order_id:
            return payment

    raise HTTPException(
        status_code=404,
        detail="Payment not found for this order"
    )


# Update payment status
@app.put("/payments/{payment_id}/status")
def update_payment_status(payment_id: int, status: str):

    allowed_statuses = ["success", "failed", "refunded"]

    if status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid payment status"
        )

    for payment in payments:
        if payment["id"] == payment_id:
            payment["status"] = status

            return {
                "message": "Payment status updated",
                "payment": payment
            }

    raise HTTPException(
        status_code=404,
        detail="Payment not found"
    )
