from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
import sqlite3

app = FastAPI()

db_path = "./database/hotel_orders.db"

# Database setup
def get_db_connection():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

# Models
class MenuItem(BaseModel):
    name: str
    price: float

class Order(BaseModel):
    guest_name: str
    items: list
    status: str = "Pending"

# Routes
@app.post("/addMenuItem")
def add_menu_item(item: MenuItem):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO menu (name, price) VALUES (?, ?)", (item.name, item.price))
    conn.commit()
    conn.close()
    return {"message": "Menu item added"}

@app.get("/getMenu")
def get_menu():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM menu")
    menu = cursor.fetchall()
    conn.close()
    return {"menu": [dict(row) for row in menu]}

@app.post("/createOrder")
def create_order(order: Order):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO orders (guest_name, items, status) VALUES (?, ?, ?)", (order.guest_name, ",".join(order.items), order.status))
    conn.commit()
    conn.close()
    return {"message": "Order created"}

@app.get("/getOrders")
def get_orders(role: str = Query(...)):
    if role not in ["staff", "admin"]:
        raise HTTPException(status_code=403, detail="Unauthorized")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders")
    orders = cursor.fetchall()
    conn.close()
    return {"orders": [dict(row) for row in orders]}

@app.post("/updateOrderStatus")
def update_order_status(order_id: int, status: str, role: str = Query(...)):
    if role != "staff":
        raise HTTPException(status_code=403, detail="Unauthorized")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
    conn.commit()
    conn.close()
    return {"message": "Order status updated"}