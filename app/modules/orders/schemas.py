# app/modules/orders/schemas.py
from pydantic import BaseModel
from typing import List, Optional

class OrderItemCreate(BaseModel):
    product_id: str
    qty: int
    note: Optional[str] = None

class OrderCreate(BaseModel):
    store_id: str
    table_id: Optional[str] = None
    items: List[OrderItemCreate]

class OrderStatusUpdate(BaseModel):
    status: str  # pending/confirmed/cooking/done/cancelled...

class OrderOut(BaseModel):
    id: str
    store_id: str
    status: str
