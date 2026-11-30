import json
from typing import Any
from uuid import UUID

import allure
import httpx

from config.settings import Settings


class PizzaDeliveryApiClient:
    """HTTP client for Pizza Delivery CRUD and Seminar Workflow endpoints."""

    def __init__(self, settings: Settings) -> None:
        self._client = httpx.Client(
            base_url=settings.base_url,
            timeout=settings.timeout_seconds,
            headers={"Accept": "application/json"},
        )

    def close(self) -> None:
        self._client.close()

    def _request(
        self,
        method: str,
        path: str,
        *,
        json_body: Any = None,
        params: dict[str, Any] | None = None,
    ) -> httpx.Response:
        step_title = f"{method} {path}"
        with allure.step(step_title):
            if json_body is not None:
                allure.attach(
                    json.dumps(json_body, indent=2, ensure_ascii=False),
                    name="Request JSON",
                    attachment_type=allure.attachment_type.JSON,
                )
            if params:
                allure.attach(
                    json.dumps(params, indent=2, ensure_ascii=False),
                    name="Query Params",
                    attachment_type=allure.attachment_type.JSON,
                )

            response = self._client.request(
                method=method,
                url=path,
                json=json_body,
                params=params,
            )

            body_text = response.text
            if body_text:
                try:
                    formatted = json.dumps(response.json(), indent=2, ensure_ascii=False)
                    attachment_type = allure.attachment_type.JSON
                except ValueError:
                    formatted = body_text
                    attachment_type = allure.attachment_type.TEXT
                allure.attach(
                    formatted,
                    name=f"Response ({response.status_code})",
                    attachment_type=attachment_type,
                )
            return response

    # --- Orders CRUD API ---

    def create_order(self, payload: dict[str, Any]) -> httpx.Response:
        return self._request("POST", "/orders", json_body=payload)

    def get_order(self, order_id: UUID | str) -> httpx.Response:
        return self._request("GET", f"/orders/{order_id}")

    def list_orders(self) -> httpx.Response:
        return self._request("GET", "/orders")

    def change_status(self, order_id: UUID | str, status: str | None) -> httpx.Response:
        return self._request("PATCH", f"/orders/{order_id}/status", json_body={"status": status})

    def cancel_order(self, order_id: UUID | str, reason: str | None = None) -> httpx.Response:
        params = {"reason": reason} if reason is not None else None
        return self._request("DELETE", f"/orders/{order_id}", params=params)

    def remove_order(self, order_id: UUID | str, reason: str | None = None) -> httpx.Response:
        params = {"reason": reason} if reason is not None else None
        return self._request("DELETE", f"/orders/{order_id}/remove", params=params)

    # --- Seminar Workflow API ---

    def workflow_create_order(self, payload: dict[str, Any]) -> httpx.Response:
        return self._request("POST", "/seminar/workflow/orders", json_body=payload)

    def workflow_receive_payment(self, order_id: UUID | str) -> httpx.Response:
        return self._request("POST", f"/seminar/workflow/orders/{order_id}/payment-received")

    def workflow_start_cooking(self, order_id: UUID | str) -> httpx.Response:
        return self._request("POST", f"/seminar/workflow/orders/{order_id}/start-cooking")

    def workflow_assign_courier(self, order_id: UUID | str) -> httpx.Response:
        return self._request("POST", f"/seminar/workflow/orders/{order_id}/assign-courier")

    def workflow_deliver(self, order_id: UUID | str) -> httpx.Response:
        return self._request("POST", f"/seminar/workflow/orders/{order_id}/deliver")

    def workflow_get_board(self, order_id: UUID | str) -> httpx.Response:
        return self._request("GET", f"/seminar/workflow/orders/{order_id}/board")
