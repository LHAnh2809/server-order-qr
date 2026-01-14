# app/modules/orders/service.py
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.core.events import emit
from app.modules.orders.schemas import OrderCreate, OrderOut

# TODO: import model Order/OrderItem thật của bạn
# from app.models.order import Order, OrderItem

async def create_order(db: AsyncSession, body: OrderCreate) -> OrderOut:
    """
    Transaction tạo order + items.
    Sau đó emit event cho:
    - room store:{store_id}
    - room kitchen:{store_id}
    """
    # NOTE: đây là skeleton, bạn thay bằng ORM thật.
    # async with db.begin():
    #   order = Order(...)
    #   db.add(order)
    #   await db.flush()  # lấy order.id
    #   for item in body.items:
    #       db.add(OrderItem(order_id=order.id, ...))

    fake_order_id = "temp"
    result = OrderOut(id=fake_order_id, store_id=body.store_id, status="pending")

    await emit(f"store:{body.store_id}", "order.created", {"order_id": fake_order_id})
    await emit(f"kitchen:{body.store_id}", "kitchen.ticket_new", {"order_id": fake_order_id})

    return result

async def update_order_status(db: AsyncSession, order_id: str, status_value: str) -> OrderOut:
    """
    Update status order và emit realtime.
    """
    # order = await db.get(Order, order_id)
    order = None
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy đơn hàng")

    # order.status = status_value
    # await db.commit()
    # await db.refresh(order)

    store_id = getattr(order, "store_id", None)

    await emit(f"order:{order_id}", "order.status_updated", {"order_id": order_id, "status": status_value})
    if store_id:
        await emit(f"store:{store_id}", "order.status_updated", {"order_id": order_id, "status": status_value})

    return OrderOut(id=str(order_id), store_id=str(store_id), status=status_value)
