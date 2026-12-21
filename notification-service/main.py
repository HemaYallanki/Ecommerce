
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime

app = FastAPI(title="E-commerce Notification Service")

# Temporary in-memory storage
notifications = []


class Notification(BaseModel):
    id: int
    user_id: int
    order_id: int
    email: str
    message: str
    notification_type: str


@app.get("/")
def home():
    return {
        "message": "Notification Service is running"
    }


# Create notification
@app.post("/notifications")
def create_notification(notification: Notification):

    # Check duplicate notification ID
    if any(n["id"] == notification.id for n in notifications):
        raise HTTPException(
            status_code=409,
            detail="Notification already exists"
        )

    notification_data = notification.model_dump()

    notification_data["status"] = "sent"
    notification_data["created_at"] = datetime.now().isoformat()

    notifications.append(notification_data)

    return {
        "message": "Notification created successfully",
        "notification": notification_data
    }


# Get all notifications
@app.get("/notifications")
def get_notifications():
    return notifications


# Get notification by ID
@app.get("/notifications/{notification_id}")
def get_notification(notification_id: int):

    for notification in notifications:
        if notification["id"] == notification_id:
            return notification

    raise HTTPException(
        status_code=404,
        detail="Notification not found"
    )


# Get notifications by order ID
@app.get("/notifications/order/{order_id}")
def get_notifications_by_order(order_id: int):

    result = [
        notification
        for notification in notifications
        if notification["order_id"] == order_id
    ]

    return result


# Delete notification
@app.delete("/notifications/{notification_id}")
def delete_notification(notification_id: int):

    for notification in notifications:
        if notification["id"] == notification_id:
            notifications.remove(notification)

            return {
                "message": "Notification deleted successfully"
            }

    raise HTTPException(
        status_code=404,
        detail="Notification not found"
    )
