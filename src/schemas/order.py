import uuid
from decimal import Decimal

from pydantic import BaseModel, Field


class AddProductToOrderRequest(BaseModel):
    nomenclature_id: uuid.UUID = Field(..., description="ID номенклатуры")
    quantity: int = Field(..., gt=0, description="Количество")


class OrderLineResponse(BaseModel):
    id: uuid.UUID
    order_id: uuid.UUID
    nomenclature_id: uuid.UUID
    quantity: int
    amount: Decimal = Field(
        ...,
        ge=Decimal("0.00"),
        description="Сумма заказа",
        examples=[Decimal("129999.99")],
    )
