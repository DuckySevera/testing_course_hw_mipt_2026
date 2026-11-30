from collections.abc import Callable
from uuid import uuid4

import allure
import pytest

from client import PizzaDeliveryApiClient
from data import FORBIDDEN_TRANSITIONS
from models import ApiErrorResponse, OrderResponse


@allure.epic("Pizza Delivery API")
@allure.feature("Order Status Transitions")
class TestChangeOrderStatus:
    @pytest.mark.positive
    @allure.story("Full happy-path delivery lifecycle")
    @allure.title("Order transitions CREATED -> PAID -> COOKING -> OUT_FOR_DELIVERY -> DELIVERED")
    def test_full_delivery_lifecycle(
        self,
        api_client: PizzaDeliveryApiClient,
        create_order: Callable[..., OrderResponse],
    ) -> None:
        order = create_order()
        assert order.status == "CREATED"

        for next_status in ("PAID", "COOKING", "OUT_FOR_DELIVERY", "DELIVERED"):
            response = api_client.change_status(order.id, next_status)
            assert response.status_code == 200
            updated = OrderResponse.model_validate(response.json())
            assert updated.id == order.id
            assert updated.status == next_status

    @pytest.mark.positive
    @allure.story("Cancellation via status PATCH")
    @pytest.mark.parametrize("setup_statuses", [[], ["PAID"], ["PAID", "COOKING"]], ids=["from-CREATED", "from-PAID", "from-COOKING"])
    def test_patch_status_to_cancelled(
        self,
        api_client: PizzaDeliveryApiClient,
        create_order: Callable[..., OrderResponse],
        setup_statuses: list[str],
    ) -> None:
        allure.dynamic.title(f"PATCH status to CANCELLED ({setup_statuses or ['CREATED']})")
        order = create_order(statuses=setup_statuses)

        response = api_client.change_status(order.id, "CANCELLED")

        assert response.status_code == 200
        updated = OrderResponse.model_validate(response.json())
        assert updated.status == "CANCELLED"

    @pytest.mark.negative
    @allure.story("Forbidden business-rule transitions")
    @pytest.mark.parametrize(
        "case_name,setup_statuses,target_status",
        FORBIDDEN_TRANSITIONS,
        ids=[c[0] for c in FORBIDDEN_TRANSITIONS],
    )
    def test_forbidden_status_transition_returns_409(
        self,
        api_client: PizzaDeliveryApiClient,
        create_order: Callable[..., OrderResponse],
        case_name: str,
        setup_statuses: list[str],
        target_status: str,
    ) -> None:
        allure.dynamic.title(f"Forbidden status transition returns 409 ({case_name})")
        order = create_order(statuses=setup_statuses)

        response = api_client.change_status(order.id, target_status)

        assert response.status_code == 409
        error = ApiErrorResponse.model_validate(response.json())
        assert error.status == 409
        assert error.error == "Conflict"
        assert error.path == f"/orders/{order.id}/status"
        assert "Illegal status transition" in error.message

    @pytest.mark.negative
    @allure.story("Invalid status value")
    @pytest.mark.parametrize("bad_status", ["", "   ", "UNKNOWN_STATUS"], ids=["empty", "spaces", "unknown"])
    def test_invalid_status_value_returns_400(
        self,
        api_client: PizzaDeliveryApiClient,
        create_order: Callable[..., OrderResponse],
        bad_status: str,
    ) -> None:
        allure.dynamic.title(f"Invalid status value returns 400 ({bad_status!r})")
        order = create_order()

        response = api_client.change_status(order.id, bad_status)

        assert response.status_code == 400
        error = ApiErrorResponse.model_validate(response.json())
        assert error.status == 400
        assert error.error == "Bad Request"

    @pytest.mark.negative
    @allure.story("Change status with invalid UUID")
    @allure.title("PATCH status with malformed UUID returns 400")
    def test_change_status_invalid_uuid_returns_400(self, api_client: PizzaDeliveryApiClient) -> None:
        response = api_client.change_status("invalid-uuid", "PAID")

        assert response.status_code == 400
        error = ApiErrorResponse.model_validate(response.json())
        assert error.status == 400
        assert error.error == "Bad Request"
        assert error.path == "/orders/invalid-uuid/status"

    @pytest.mark.negative
    @allure.story("Change status for unknown order")
    @allure.title("PATCH status for non-existent UUID returns 404")
    def test_change_status_not_found(self, api_client: PizzaDeliveryApiClient) -> None:
        unknown_id = uuid4()

        response = api_client.change_status(unknown_id, "PAID")

        assert response.status_code == 404
        error = ApiErrorResponse.model_validate(response.json())
        assert error.status == 404
        assert error.error == "Not Found"
        assert error.path == f"/orders/{unknown_id}/status"
