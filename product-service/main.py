
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="E-commerce Product API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Product(BaseModel):
    id: int
    name: str
    price: float
    stock: int

products = []

@app.get("/")
def home():
    return {"message": "Product API is running"}

@app.post("/products")
def create_product(product: Product):
    if any(p["id"] == product.id for p in products):
        raise HTTPException(status_code=409, detail="Product already exists")

    products.append(product.model_dump())
    return {"message": "Product created", "product": product}

@app.get("/products")
def get_products():
    return products

@app.get("/products/{product_id}")
def get_product(product_id: int):
    for product in products:
        if product["id"] == product_id:
            return product

    raise HTTPException(status_code=404, detail="Product not found")

@app.put("/products/{product_id}")
def update_product(product_id: int, updated: Product):
    for index, product in enumerate(products):
        if product["id"] == product_id:
            if updated.id != product_id:
                raise HTTPException(status_code=400, detail="ID cannot change")
            products[index] = updated.model_dump()
            return {"message": "Product updated"}

    raise HTTPException(status_code=404, detail="Product not found")

@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    for product in products:
        if product["id"] == product_id:
            products.remove(product)
            return {"message": "Product deleted"}

    raise HTTPException(status_code=404, detail="Product not found")
