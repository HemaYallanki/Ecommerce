
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="E-commerce Order API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PRODUCT_API = "http://127.0.0.1:8001"

class Order(BaseModel):
    id: int
    product_id: int
    quantity: int

orders = []

@app.get("/")
def home():
    return {"message": "Order API is running"}

@app.post("/orders")
async def create_order(order: Order):

    if order.quantity <= 0:
        raise HTTPException(status_code=400, detail="Invalid quantity")

    if any(o["id"] == order.id for o in orders):
        raise HTTPException(status_code=409, detail="Order already exists")

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{PRODUCT_API}/products/{order.product_id}"
        )

    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="Product not found")

    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Product service error")

    product = response.json()

    if product["stock"] < order.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")

    order_data = order.model_dump()
    order_data["product_name"] = product["name"]
    order_data["total_price"] = product["price"] * order.quantity
    order_data["status"] = "created"

    orders.append(order_data)

    return {"message": "Order created", "order": order_data}

@app.get("/orders")
def get_orders():
    return orders

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    for order in orders:
        if order["id"] == order_id:
            return order

    raise HTTPException(status_code=404, detail="Order not found")

@app.delete("/orders/{order_id}")
def delete_order(order_id: int):
    for order in orders:
        if order["id"] == order_id:
            orders.remove(order)
            return {"message": "Order deleted"}

    raise HTTPException(status_code=404, detail="Order not found")
