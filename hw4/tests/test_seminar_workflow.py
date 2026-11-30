from uuid import uuid4

import allure
import pytest

from client import PizzaDeliveryApiClient
from data import build_order_payload
from models import ApiErrorResponse, BoardViewResponse, WorkflowStepResponse


@allure.epic("Pizza Delivery API")
@allure.feature("Seminar Event-Storming Workflow")
class TestSeminarWorkflow:
    @pytest.mark.positive
    @pytest.mark.workflow
    @allure.story("End-to-end event-storming workflow")
    @allure.title("Order progresses through all workflow commands and updates board read model")
    def test_full_seminar_workflow(self, api_client: PizzaDeliveryApiClient) -> None:
        create_resp = api_client.workflow_create_order(build_order_payload())
        assert create_resp.status_code == 200
        created = WorkflowStepResponse.model_validate(create_resp.json())
        assert created.currentStatus == "CREATED"
        assert created.board.paymentReceived is False
        assert created.board.delivered is False

        order_id = created.orderId

        pay_resp = api_client.workflow_receive_payment(order_id)
        assert pay_resp.status_code == 200
        paid = WorkflowStepResponse.model_validate(pay_resp.json())
        assert paid.currentStatus == "PAID"
        assert paid.board.paymentReceived is True

        cook_resp = api_client.workflow_start_cooking(order_id)
        assert cook_resp.status_code == 200
        cooking = WorkflowStepResponse.model_validate(cook_resp.json())
        assert cooking.currentStatus == "COOKING"
        assert cooking.board.cookingStarted is True

        courier_resp = api_client.workflow_assign_courier(order_id)
        assert courier_resp.status_code == 200
        dispatched = WorkflowStepResponse.model_validate(courier_resp.json())
        assert dispatched.currentStatus == "OUT_FOR_DELIVERY"
        assert dispatched.board.courierAssigned is True

        deliver_resp = api_client.workflow_deliver(order_id)
        assert deliver_resp.status_code == 200
        delivered = WorkflowStepResponse.model_validate(deliver_resp.json())
        assert delivered.currentStatus == "DELIVERED"
        assert delivered.board.delivered is True

        board_resp = api_client.workflow_get_board(order_id)
        assert board_resp.status_code == 200
        board = BoardViewResponse.model_validate(board_resp.json())
        assert board.id == order_id
        assert board.currentStatus == "DELIVERED"
        assert board.paymentReceived is True
        assert board.cookingStarted is True
        assert board.courierAssigned is True
        assert board.delivered is True

    @pytest.mark.negative
    @pytest.mark.workflow
    @allure.story("Invalid workflow create payload")
    @allure.title("Create workflow order with empty items returns 400")
    def test_workflow_create_empty_items_returns_400(
        self, api_client: PizzaDeliveryApiClient
    ) -> None:
        response = api_client.workflow_create_order(build_order_payload(items=[]))

        assert response.status_code == 400
        error = ApiErrorResponse.model_validate(response.json())
        assert error.status == 400
        assert error.error == "Bad Request"
        assert error.path == "/seminar/workflow/orders"

    @pytest.mark.negative
    @pytest.mark.workflow
    @allure.story("Unknown order workflow command")
    @allure.title("Receive payment for non-existent UUID returns 404")
    def test_workflow_receive_payment_not_found(self, api_client: PizzaDeliveryApiClient) -> None:
        unknown_id = uuid4()

        response = api_client.workflow_receive_payment(unknown_id)

        assert response.status_code == 404
        error = ApiErrorResponse.model_validate(response.json())
        assert error.status == 404
        assert error.error == "Not Found"

    @pytest.mark.negative
    @pytest.mark.workflow
    @allure.story("Unknown order board")
    @allure.title("Get board for non-existent UUID returns 404")
    def test_workflow_board_not_found(self, api_client: PizzaDeliveryApiClient) -> None:
        unknown_id = uuid4()

        response = api_client.workflow_get_board(unknown_id)

        assert response.status_code == 404
        error = ApiErrorResponse.model_validate(response.json())
        assert error.status == 404
        assert error.error == "Not Found"
