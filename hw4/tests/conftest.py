from collections.abc import Callable, Iterator
from typing import Any

import pytest

from client import PizzaDeliveryApiClient
from config import settings
from data import build_order_payload
from models import OrderResponse


@pytest.fixture(scope="session")
def api_client() -> Iterator[PizzaDeliveryApiClient]:
    client = PizzaDeliveryApiClient(settings)
    try:
        yield client
    finally:
        client.close()


@pytest.fixture
def create_order(api_client: PizzaDeliveryApiClient) -> Callable[..., OrderResponse]:
    """Factory fixture that creates an order and returns the validated OrderResponse."""

    def _create(
        *,
        address: dict[str, Any] | None = None,
        items: list[dict[str, Any]] | None = None,
        statuses: list[str] | None = None,
    ) -> OrderResponse:
        payload = build_order_payload(address=address, items=items)
        response = api_client.create_order(payload)
        assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.text}"
        order = OrderResponse.model_validate(response.json())

        for status in statuses or []:
            patch_resp = api_client.change_status(order.id, status)
            assert patch_resp.status_code == 200, (
                f"Failed to advance status to {status}: {patch_resp.status_code} {patch_resp.text}"
            )
            order = OrderResponse.model_validate(patch_resp.json())

        return order

    return _create
