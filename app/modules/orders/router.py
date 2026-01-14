# app/modules/orders/router.py
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db

from app.modules.orders.schemas import OrderCreate, OrderOut, OrderStatusUpdate
from app.modules.orders import service

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("", response_model=OrderOut)
async def create_order(body: OrderCreate, db: AsyncSession = Depends(get_db)):
    return await service.create_order(db, body)

@router.patch("/{order_id}/status", response_model=OrderOut)
async def update_status(order_id: str, body: OrderStatusUpdate, db: AsyncSession = Depends(get_db)):
    return await service.update_order_status(db, order_id, body.status)
