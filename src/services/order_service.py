import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import Nomenclature, Order, OrderLine


class OrderNotFoundError(Exception):
    """Заказ не найден."""


class NomenclatureNotFoundError(Exception):
    """Номенклатура не найдена."""


class InsufficientStockError(Exception):
    """Недостаточно товара в наличии."""

    def __init__(self, available: str | None = None) -> None:
        self.available = available
        super().__init__(f"Недостаточно товара в наличии. Доступно: {available or '0'}")


async def add_product_to_order(
    session: AsyncSession,
    order_id: uuid.UUID,
    nomenclature_id: uuid.UUID,
    quantity: int,
) -> OrderLine:
    """
    Добавляет товар в заказ. Если позиция уже есть — увеличивает количество.
    Иначе создаёт новую позицию. Проверяет наличие товара на складе.
    """
    order = await session.get(Order, order_id)
    if order is None:
        raise OrderNotFoundError(f"Заказ {order_id} не найден")

    nomenclature = await session.get(Nomenclature, nomenclature_id)
    if nomenclature is None:
        raise NomenclatureNotFoundError(f"Номенклатура {nomenclature_id} не найдена")

    # Количество товара, зарезервированного по всем заказам для данной номенклатуры
    total_reserved_result = await session.execute(
        select(func.coalesce(func.sum(OrderLine.quantity), 0)).where(
            OrderLine.nomenclature_id == nomenclature_id,
        ),
    )
    total_reserved = int(total_reserved_result.scalar_one())

    # total_reserved + quantity не должно превышать количество на складе
    stock = nomenclature.quantity
    if total_reserved + quantity > stock:
        raise InsufficientStockError(available=str(stock - total_reserved))

    # Существующая позиция в заказе
    existing_order_line = await session.execute(
        select(OrderLine).where(
            OrderLine.order_id == order_id,
            OrderLine.nomenclature_id == nomenclature_id,
        ),
    )
    order_line = existing_order_line.scalars().one_or_none()

    if order_line:
        order_line.quantity += quantity
        order_line.amount = nomenclature.price * order_line.quantity
    else:
        # Создаём новую позицию в заказе
        order_line = OrderLine(
            order_id=order_id,
            nomenclature_id=nomenclature_id,
            quantity=quantity,
            amount=nomenclature.price * quantity,
        )
    session.add(order_line)
    await session.flush()

    return order_line
