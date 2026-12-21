
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="E-commerce User Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# User request model
class User(BaseModel):
    id: int
    name: str
    email: EmailStr
    password: str


# Temporary in-memory storage
users = []


@app.get("/")
def home():
    return {"message": "User Service is running"}


# Register user
@app.post("/users")
def create_user(user: User):

    if any(u["id"] == user.id for u in users):
        raise HTTPException(
            status_code=409,
            detail="User ID already exists"
        )

    if any(u["email"] == user.email for u in users):
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    user_data = user.model_dump()

    users.append(user_data)

    return {
        "message": "User registered successfully",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    }


# Get all users
@app.get("/users")
def get_users():
    return [
        {
            "id": u["id"],
            "name": u["name"],
            "email": u["email"]
        }
        for u in users
    ]


# Get user by ID
@app.get("/users/{user_id}")
def get_user(user_id: int):

    for user in users:
        if user["id"] == user_id:
            return {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"]
            }

    raise HTTPException(
        status_code=404,
        detail="User not found"
    )


# Delete user
@app.delete("/users/{user_id}")
def delete_user(user_id: int):

    for user in users:
        if user["id"] == user_id:
            users.remove(user)

            return {"message": "User deleted successfully"}

    raise HTTPException(
        status_code=404,
        detail="User not found"
    )
