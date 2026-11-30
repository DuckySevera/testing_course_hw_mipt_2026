from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

OrderStatus = Literal[
    "CREATED",
    "PAID",
    "COOKING",
    "OUT_FOR_DELIVERY",
    "DELIVERED",
    "CANCELLED",
]
PizzaSize = Literal["SMALL", "MEDIUM", "LARGE"]
DeliveryZone = Literal["CENTER", "OUTSKIRTS"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class AddressModel(StrictModel):
    city: str
    street: str
    house: str
    apartment: str | None = None
    postcode: str


class PizzaItemModel(StrictModel):
    name: str
    size: PizzaSize
    qty: int = Field(gt=0)


class OrderResponse(StrictModel):
    id: UUID
    address: AddressModel
    items: list[PizzaItemModel] = Field(min_length=1)
    status: OrderStatus
    totalAmount: Decimal
    currency: str
    deliveryZone: DeliveryZone
    cancellationReason: str | None = None


class OrderSummaryResponse(StrictModel):
    id: UUID
    status: OrderStatus
    totalAmount: Decimal
    currency: str
    deliveryZone: DeliveryZone


class ApiErrorResponse(StrictModel):
    timestamp: datetime
    status: int
    error: str
    message: str
    path: str


class BoardViewResponse(StrictModel):
    id: UUID
    currentStatus: OrderStatus
    totalAmount: Decimal
    currency: str
    deliveryZone: DeliveryZone
    paymentReceived: bool
    cookingStarted: bool
    courierAssigned: bool
    delivered: bool
    nextSuggestedCommand: str | None = None


class WorkflowStepResponse(StrictModel):
    orderId: UUID
    executedCommand: str
    emittedEvent: str
    currentStatus: OrderStatus
    policyName: str | None = None
    suggestedNextCommand: str | None = None
    explanation: str | None = None
    board: BoardViewResponse
