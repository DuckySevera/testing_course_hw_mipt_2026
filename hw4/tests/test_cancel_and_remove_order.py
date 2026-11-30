from collections.abc import Callable
from uuid import uuid4

import allure
import pytest

from client import PizzaDeliveryApiClient
from models import ApiErrorResponse, OrderResponse, OrderSummaryResponse


@allure.epic("Pizza Delivery API")
@allure.feature("Order Cancellation and Removal")
class TestCancelAndRemoveOrder:
    @pytest.mark.positive
    @allure.story("Cancel order with reason")
    @pytest.mark.parametrize("setup_statuses", [[], ["PAID"], ["PAID", "COOKING"]], ids=["CREATED", "PAID", "COOKING"])
    def test_cancel_order_preserves_reason(
        self,
        api_client: PizzaDeliveryApiClient,
        create_order: Callable[..., OrderResponse],
        setup_statuses: list[str],
    ) -> None:
        allure.dynamic.title(f"Cancel order from {setup_statuses[-1] if setup_statuses else 'CREATED'} saves reason")
        order = create_order(statuses=setup_statuses)
        reason = "Customer requested cancellation due to duplicate order"

        response = api_client.cancel_order(order.id, reason=f"  {reason}  ")

        assert response.status_code == 204
        assert response.text == ""

        fetched = OrderResponse.model_validate(api_client.get_order(order.id).json())
        assert fetched.status == "CANCELLED"
        assert fetched.cancellationReason == reason

    @pytest.mark.positive
    @allure.story("Idempotent cancellation retry")
    @allure.title("Repeated DELETE with the same reason returns 204")
    def test_cancel_order_idempotent_with_same_reason(
        self,
        api_client: PizzaDeliveryApiClient,
        create_order: Callable[..., OrderResponse],
    ) -> None:
        order = create_order()
        reason = "Wrong delivery address"

        first = api_client.cancel_order(order.id, reason=reason)
        second = api_client.cancel_order(order.id, reason=reason)

        assert first.status_code == 204
        assert second.status_code == 204

    @pytest.mark.negative
    @allure.story("Cancellation conflict on different reason")
    @allure.title("Repeated DELETE with a different reason returns 409 and keeps original reason")
    def test_cancel_order_conflict_with_different_reason(
        self,
        api_client: PizzaDeliveryApiClient,
        create_order: Callable[..., OrderResponse],
    ) -> None:
        order = create_order()
        original_reason = "Wrong pizza selected"
        assert api_client.cancel_order(order.id, reason=original_reason).status_code == 204

        response = api_client.cancel_order(order.id, reason="Changed my mind")

        assert response.status_code == 409
        error = ApiErrorResponse.model_validate(response.json())
        assert error.status == 409
        assert error.error == "Conflict"

        fetched = OrderResponse.model_validate(api_client.get_order(order.id).json())
        assert fetched.cancellationReason == original_reason

    @pytest.mark.negative
    @allure.story("Cancellation forbidden for late statuses")
    @pytest.mark.parametrize(
        "setup_statuses",
        [
            ["PAID", "COOKING", "OUT_FOR_DELIVERY"],
            ["PAID", "COOKING", "OUT_FOR_DELIVERY", "DELIVERED"],
        ],
        ids=["OUT_FOR_DELIVERY", "DELIVERED"],
    )
    def test_cancel_order_forbidden_status_returns_409(
        self,
        api_client: PizzaDeliveryApiClient,
        create_order: Callable[..., OrderResponse],
        setup_statuses: list[str],
    ) -> None:
        allure.dynamic.title(f"Cancel order in {setup_statuses[-1]} returns 409")
        order = create_order(statuses=setup_statuses)

        response = api_client.cancel_order(order.id, reason="Too late to cancel")

        assert response.status_code == 409
        error = ApiErrorResponse.model_validate(response.json())
        assert error.status == 409
        assert error.error == "Conflict"

    @pytest.mark.negative
    @allure.story("Cancellation parameter validation")
    @pytest.mark.parametrize(
        "reason",
        [None, "", "   ", "x" * 1001],
        ids=["missing-reason", "empty-reason", "blank-reason", "too-long-1001"],
    )
    def test_cancel_order_invalid_reason_returns_400(
        self,
        api_client: PizzaDeliveryApiClient,
        create_order: Callable[..., OrderResponse],
        reason: str | None,
    ) -> None:
        allure.dynamic.title(f"Cancel order with invalid reason returns 400")
        order = create_order()

        response = api_client.cancel_order(order.id, reason=reason)

        assert response.status_code == 400
        error = ApiErrorResponse.model_validate(response.json())
        assert error.status == 400
        assert error.error == "Bad Request"

    @pytest.mark.negative
    @allure.story("Cancel non-existent order")
    @allure.title("Cancel unknown UUID returns 404")
    def test_cancel_order_not_found(self, api_client: PizzaDeliveryApiClient) -> None:
        unknown_id = uuid4()

        response = api_client.cancel_order(unknown_id, reason="Order does not exist")

        assert response.status_code == 404
        error = ApiErrorResponse.model_validate(response.json())
        assert error.status == 404
        assert error.error == "Not Found"

    @pytest.mark.positive
    @allure.story("Permanent order removal")
    @allure.title("DELETE /orders/{id}/remove deletes order permanently")
    def test_remove_order_deletes_permanently(
        self,
        api_client: PizzaDeliveryApiClient,
        create_order: Callable[..., OrderResponse],
    ) -> None:
        order = create_order()

        remove_resp = api_client.remove_order(order.id, reason="Created by mistake")
        assert remove_resp.status_code == 204

        get_resp = api_client.get_order(order.id)
        assert get_resp.status_code == 404

        summaries = [OrderSummaryResponse.model_validate(item) for item in api_client.list_orders().json()]
        assert all(item.id != order.id for item in summaries)

        second_remove = api_client.remove_order(order.id, reason="Created by mistake")
        assert second_remove.status_code == 404

    @pytest.mark.positive
    @allure.story("Remove already cancelled order with matching reason")
    @allure.title("Remove CANCELLED order succeeds when reason matches stored reason")
    def test_remove_cancelled_order_with_matching_reason(
        self,
        api_client: PizzaDeliveryApiClient,
        create_order: Callable[..., OrderResponse],
    ) -> None:
        order = create_order()
        reason = "Duplicate test order"
        assert api_client.cancel_order(order.id, reason=reason).status_code == 204

        response = api_client.remove_order(order.id, reason=reason)
        assert response.status_code == 204
        assert api_client.get_order(order.id).status_code == 404

    @pytest.mark.negative
    @allure.story("Remove cancelled order with mismatched reason")
    @allure.title("Remove CANCELLED order with different reason returns 409")
    def test_remove_cancelled_order_with_different_reason_returns_409(
        self,
        api_client: PizzaDeliveryApiClient,
        create_order: Callable[..., OrderResponse],
    ) -> None:
        order = create_order()
        assert api_client.cancel_order(order.id, reason="Original reason").status_code == 204

        response = api_client.remove_order(order.id, reason="Different reason")

        assert response.status_code == 409
        error = ApiErrorResponse.model_validate(response.json())
        assert error.status == 409
        assert error.error == "Conflict"
