from collections.abc import Callable
from uuid import uuid4

import allure
import pytest

from client import PizzaDeliveryApiClient
from models import ApiErrorResponse, OrderResponse, OrderSummaryResponse


@allure.epic("Pizza Delivery API")
@allure.feature("Order Retrieval")
class TestGetAndListOrders:
    @pytest.mark.positive
    @allure.story("Get order by UUID")
    @allure.title("Get existing order returns full order structure")
    def test_get_order_by_id(
        self,
        api_client: PizzaDeliveryApiClient,
        create_order: Callable[..., OrderResponse],
    ) -> None:
        created = create_order()

        response = api_client.get_order(created.id)

        assert response.status_code == 200
        fetched = OrderResponse.model_validate(response.json())
        assert fetched == created

    @pytest.mark.positive
    @allure.story("List orders")
    @allure.title("List orders contains newly created order summary")
    def test_list_orders_contains_created_order(
        self,
        api_client: PizzaDeliveryApiClient,
        create_order: Callable[..., OrderResponse],
    ) -> None:
        created = create_order()

        response = api_client.list_orders()

        assert response.status_code == 200
        raw_items = response.json()
        assert isinstance(raw_items, list)
        summaries = [OrderSummaryResponse.model_validate(item) for item in raw_items]
        matching = [item for item in summaries if item.id == created.id]
        assert len(matching) == 1
        assert matching[0].status == created.status
        assert matching[0].totalAmount == created.totalAmount
        assert matching[0].currency == created.currency
        assert matching[0].deliveryZone == created.deliveryZone

    @pytest.mark.negative
    @allure.story("Get non-existent order")
    @allure.title("Get order with unknown UUID returns 404")
    def test_get_order_not_found(self, api_client: PizzaDeliveryApiClient) -> None:
        unknown_id = uuid4()

        response = api_client.get_order(unknown_id)

        assert response.status_code == 404
        error = ApiErrorResponse.model_validate(response.json())
        assert error.status == 404
        assert error.error == "Not Found"
        assert error.path == f"/orders/{unknown_id}"

    @pytest.mark.negative
    @allure.story("Get order with malformed UUID")
    @allure.title("Get order with invalid UUID format returns 400")
    def test_get_order_invalid_uuid(self, api_client: PizzaDeliveryApiClient) -> None:
        response = api_client.get_order("not-a-valid-uuid")

        assert response.status_code == 400
        error = ApiErrorResponse.model_validate(response.json())
        assert error.status == 400
        assert error.error == "Bad Request"
        assert error.path == "/orders/not-a-valid-uuid"
