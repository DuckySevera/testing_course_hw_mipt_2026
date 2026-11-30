from decimal import Decimal
from typing import Any

import allure
import pytest

from client import PizzaDeliveryApiClient
from data import (
    CENTER_ADDRESS,
    DELIVERY_ZONE_CASES,
    INVALID_ORDER_PAYLOADS,
    OUTSKIRTS_ADDRESS,
    PRICING_CASES,
    build_order_payload,
)
from models import ApiErrorResponse, OrderResponse


@allure.epic("Pizza Delivery API")
@allure.feature("Order Creation")
class TestCreateOrder:
    @pytest.mark.positive
    @allure.story("Price calculation by size and quantity")
    @pytest.mark.parametrize("case_name,items,expected_total", PRICING_CASES, ids=[c[0] for c in PRICING_CASES])
    def test_create_order_calculates_total_price(
        self,
        api_client: PizzaDeliveryApiClient,
        case_name: str,
        items: list[dict[str, Any]],
        expected_total: Decimal,
    ) -> None:
        allure.dynamic.title(f"Create order calculates price ({case_name})")
        payload = build_order_payload(items=items)

        response = api_client.create_order(payload)

        assert response.status_code == 201
        order = OrderResponse.model_validate(response.json())
        assert response.headers.get("location") == f"/orders/{order.id}"
        assert order.status == "CREATED"
        assert order.currency == "EUR"
        assert order.totalAmount == expected_total
        assert order.cancellationReason is None
        assert len(order.items) == len(items)

    @pytest.mark.positive
    @allure.story("Delivery zone resolution by postcode")
    @pytest.mark.parametrize(
        "case_name,postcode,expected_zone",
        DELIVERY_ZONE_CASES,
        ids=[c[0] for c in DELIVERY_ZONE_CASES],
    )
    def test_create_order_resolves_delivery_zone(
        self,
        api_client: PizzaDeliveryApiClient,
        case_name: str,
        postcode: str,
        expected_zone: str,
    ) -> None:
        allure.dynamic.title(f"Create order resolves zone ({case_name})")
        address = {**CENTER_ADDRESS, "postcode": postcode}
        payload = build_order_payload(address=address)

        response = api_client.create_order(payload)

        assert response.status_code == 201
        order = OrderResponse.model_validate(response.json())
        assert order.deliveryZone == expected_zone

    @pytest.mark.positive
    @allure.story("Optional apartment field")
    @allure.title("Create order without apartment succeeds")
    def test_create_order_without_apartment(self, api_client: PizzaDeliveryApiClient) -> None:
        payload = build_order_payload(address=OUTSKIRTS_ADDRESS)

        response = api_client.create_order(payload)

        assert response.status_code == 201
        order = OrderResponse.model_validate(response.json())
        assert order.address.apartment is None
        assert order.deliveryZone == "OUTSKIRTS"

    @pytest.mark.negative
    @allure.story("Validation errors on invalid payloads")
    @pytest.mark.parametrize(
        "case_name,payload",
        INVALID_ORDER_PAYLOADS,
        ids=[c[0] for c in INVALID_ORDER_PAYLOADS],
    )
    def test_create_order_rejects_invalid_payload(
        self,
        api_client: PizzaDeliveryApiClient,
        case_name: str,
        payload: dict[str, Any],
    ) -> None:
        allure.dynamic.title(f"Create order rejects invalid payload ({case_name})")

        response = api_client.create_order(payload)

        assert response.status_code == 400
        error = ApiErrorResponse.model_validate(response.json())
        assert error.status == 400
        assert error.error == "Bad Request"
        assert error.path == "/orders"
        assert error.message
