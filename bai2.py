from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

orders_db = [
    {"id": 1, "customer_name": "Nguyen Van A", "status": "PENDING"},
    {"id": 2, "customer_name": "Tran Thi B", "status": "SHIPPING"}
]

class StatusUpdate(BaseModel):
    status: str

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    return next((o for o in orders_db if o["id"] == order_id), None)

"""
========================================================================================================================
5. BANG TEST CASE (Yeu cau dau ra)
========================================================================================================================
STT | Input                     | Current (HTTP + Body)     | Expected           | Error
---|---------------------------|---------------------------|--------------------|--------------------------------------
1  | PUT /orders/999/status    | 200 OK                    | 404 Not Found      | Lot luong: Chi print() chu khong raise

   | {"status": "SHIPPING"}    | {"data": null, ...}       | {"detail": ".."}   | khien code tiep tuc chay xuong duoi.
---|---------------------------|---------------------------|--------------------|--------------------------------------
2  | PUT /orders/1/status      | 200 OK                    | 400 Bad Request    | Magic Number: Tra ve HTTP 200 gia cho

   | {"status": "TRONG_SANG"}  | {"error": ".."}           | {"detail": ".."}   | logic loi; khong dung Enum validate.

========================================================================================================================
6. DANH GIA CHUNG VE LEGACY CODE
========================================================================================================================
- Vi pham "Dung thi return - Sai thi raise": Khong dung HTTPException de ngat luong ngay khi sai.
- Anti-pattern: Dung ma HTTP 200 de bọc loi ben trong Body, gay danh lua he thong Frontend.
"""
@app.put("/orders/{order_id}/status")
def update_order_status(order_id: int, data: StatusUpdate):
    order = next((o for o in orders_db if o["id"] == order_id), None)
    
    # LOI 1: Lot luong - Chi print thong bao ra log ma khong raise HTTPException, code van tiep tuc chay tiep xuong duoi.
    if not order:
        print("Order not found!") 
        
    # LOI 2: Dung Magic String cung ["PENDING", "SHIPPING", "DELIVERED"] rai rac trong code thay vi Enum tap trung.
    # LOI 3: Tra ve HTTP 200 kem body "error" thay vi dung ma HTTP 400 Bad Request chuan.
    if data.status not in ["PENDING", "SHIPPING", "DELIVERED"]:
        return {"error": "Trang thai khong hop le"} 
        
    if order:
        order["status"] = data.status

    return {"statusCode": 200, "message": "Cap nhat thanh cong", "data": order}
"""
7. GIAI PHAP KHAC PHUC
"""
from enum import Enum
from fastapi import HTTPException, status

class OrderStatus(str, Enum):
    PENDING = "PENDING"
    SHIPPING = "SHIPPING"
    DELIVERED = "DELIVERED"

class StatusUpdateRefactored(BaseModel):
    status: OrderStatus

@app.put("/orders/{order_id}/status-clean")
def update_status_clean(order_id: int, data: StatusUpdateRefactored):
    order = next((o for o in orders_db if o["id"] == order_id), None)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found!")
    order["status"] = data.status
    return {"message": "Cap nhat thanh cong", "data": order}



