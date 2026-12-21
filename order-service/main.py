
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import requests

app = FastAPI(title="E-commerce Order API")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Microservice URLs
PRODUCT_API = "http://127.0.0.1:8001"
USER_API = "http://127.0.0.1:8003"
PAYMENT_API = "http://127.0.0.1:8004"


# Order request model
class Order(BaseModel):
    id: int
    user_id: int
    product_id: int
    quantity: int
    payment_method: str


# Temporary in-memory storage
orders = []


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "E-commerce Order Service is running"
    }


# Create order
@app.post("/orders")
def create_order(order: Order):

    # 1. Validate quantity
    if order.quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid quantity"
        )

    # 2. Check duplicate order
    if any(o["id"] == order.id for o in orders):
        raise HTTPException(
            status_code=409,
            detail="Order already exists"
        )

    # 3. Validate user through User Service
    try:
        user_response = requests.get(
            f"{USER_API}/users/{order.user_id}",
            timeout=5
        )
    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="User service unavailable"
        )

    if user_response.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user_response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="User service error"
        )

    user = user_response.json()

    # 4. Validate product through Product Service
    try:
        product_response = requests.get(
            f"{PRODUCT_API}/products/{order.product_id}",
            timeout=5
        )
    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Product service unavailable"
        )

    if product_response.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    if product_response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Product service error"
        )

    product = product_response.json()

    # 5. Validate stock availability
    if product["stock"] < order.quantity:
        raise HTTPException(
            status_code=400,
            detail="Insufficient stock"
        )

    # 6. Calculate total price
    total_price = product["price"] * order.quantity

    # 7. Process payment through Payment Service
    try:
        payment_response = requests.post(
            f"{PAYMENT_API}/payments",
            json={
                "id": order.id,
                "order_id": order.id,
                "amount": total_price,
                "payment_method": order.payment_method
            },
            timeout=5
        )
    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Payment service unavailable"
        )

    if payment_response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Payment processing failed"
        )

    payment_result = payment_response.json()
    payment = payment_result["payment"]

    # 8. Prepare order data
    order_data = order.model_dump()

    order_data["user_name"] = user["name"]
    order_data["user_email"] = user["email"]

    order_data["product_name"] = product["name"]
    order_data["product_price"] = product["price"]

    order_data["total_price"] = total_price

    order_data["payment_id"] = payment["id"]
    order_data["payment_reference"] = payment["payment_reference"]
    order_data["payment_status"] = payment["status"]

    order_data["status"] = (
        "confirmed" if payment["status"] == "success"
        else "payment_failed"
    )

    # 9. Save order
    orders.append(order_data)

    return {
        "message": "Order created successfully",
        "order": order_data
    }


# Get all orders
@app.get("/orders")
def get_orders():
    return orders


# Get order by ID
@app.get("/orders/{order_id}")
def get_order(order_id: int):

    for order in orders:
        if order["id"] == order_id:
            return order

    raise HTTPException(
        status_code=404,
        detail="Order not found"
    )


# Delete order
@app.delete("/orders/{order_id}")
def delete_order(order_id: int):

    for order in orders:
        if order["id"] == order_id:
            orders.remove(order)

            return {
                "message": "Order deleted successfully"
            }

    raise HTTPException(
        status_code=404,
        detail="Order not found"
    )
