import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import get_session
from schemas.order import AddProductToOrderRequest, OrderLineResponse
from services.order_service import (
    InsufficientStockError,
    NomenclatureNotFoundError,
    OrderNotFoundError,
    add_product_to_order,
)

router = APIRouter(prefix="/orders", tags=["orders"])
depends_session = Depends(get_session)


@router.post(
    "/{order_id}/lines",
    response_model=OrderLineResponse,
    status_code=201,
    summary="Добавить товар в заказ",
    description=(
        "Добавляет номенклатуру в заказ с указанным количеством. "
        "Если позиция уже есть в заказе — количество увеличивается. "
        "При недостатке товара на складе возвращается ошибка."
    ),
)
async def add_product(
    order_id: uuid.UUID,
    body: AddProductToOrderRequest,
    session: AsyncSession = depends_session,
) -> OrderLineResponse:
    try:
        order_line = await add_product_to_order(
            session,
            order_id=order_id,
            nomenclature_id=body.nomenclature_id,
            quantity=body.quantity,
        )
        return OrderLineResponse.model_validate(order_line)
    except SQLAlchemyError as err:
        raise HTTPException(
            status_code=500, detail="Ошибка обращения к базе данных."
        ) from err
    except OrderNotFoundError as err:
        raise HTTPException(status_code=404, detail="Заказ не найден") from err
    except NomenclatureNotFoundError as err:
        raise HTTPException(status_code=404, detail="Номенклатура не найдена") from err
    except InsufficientStockError as e:
        raise HTTPException(
            status_code=409,
            detail={"message": "Недостаточно товара в наличии", "available": e.available},
        ) from e
    except Exception as err:
        raise HTTPException(status_code=500, detail="Неизвестная ошибка") from err
