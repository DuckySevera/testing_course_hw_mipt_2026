import allure
from playwright.sync_api import Dialog, Page

from config.settings import Settings, settings
from data.models import DialogRecord
from pages.base_page import BasePage


class AlertsPage(BasePage):
    """Page Object for /alerts handling native alert, confirm, and prompt dialogs."""

    PATH = "/alerts"
    _FOLLOWUP_TIMEOUT_MS = 5000

    def __init__(self, page: Page, config: Settings = settings) -> None:
        super().__init__(page, config)
        self._alert_button = page.locator("#alertButton")
        self._confirm_button = page.locator("#confirmButton")
        self._prompt_button = page.locator("#promptButton")

    @allure.step("Click 'Alert' button and accept dialog")
    def trigger_alert(self) -> DialogRecord:
        records: list[DialogRecord] = []

        def handle_alert(dialog: Dialog) -> None:
            records.append(DialogRecord(dialog_type=dialog.type, message=dialog.message))
            dialog.accept()

        self._page.once("dialog", handle_alert)
        self._alert_button.click()

        if len(records) != 1:
            raise AssertionError(f"Expected 1 alert dialog, captured {len(records)}")
        return records[0]

    @allure.step("Click 'Confirm' button (accept={accept}) and accept follow-up alert")
    def trigger_confirm(self, *, accept: bool) -> tuple[DialogRecord, DialogRecord]:
        records: list[DialogRecord] = []

        def handle_followup(dialog: Dialog) -> None:
            records.append(DialogRecord(dialog_type=dialog.type, message=dialog.message))
            dialog.accept()

        def handle_confirm(dialog: Dialog) -> None:
            records.append(DialogRecord(dialog_type=dialog.type, message=dialog.message))
            self._page.once("dialog", handle_followup)
            if accept:
                dialog.accept()
            else:
                dialog.dismiss()

        self._page.once("dialog", handle_confirm)
        with self._page.expect_event(
            "dialog",
            predicate=lambda d: d.type == "alert",
            timeout=self._FOLLOWUP_TIMEOUT_MS,
        ):
            self._confirm_button.click()

        if len(records) != 2:
            raise AssertionError(f"Expected 2 dialogs (confirm + alert), captured {len(records)}")
        return records[0], records[1]

    @allure.step("Click 'Prompt' button (accept={accept}, input_value={input_value!r})")
    def trigger_prompt(
        self,
        *,
        accept: bool,
        input_value: str | None = None,
    ) -> tuple[DialogRecord, DialogRecord]:
        records: list[DialogRecord] = []

        def handle_followup(dialog: Dialog) -> None:
            records.append(DialogRecord(dialog_type=dialog.type, message=dialog.message))
            dialog.accept()

        def handle_prompt(dialog: Dialog) -> None:
            records.append(DialogRecord(dialog_type=dialog.type, message=dialog.message))
            self._page.once("dialog", handle_followup)
            if accept:
                value_to_submit = dialog.default_value if input_value is None else input_value
                dialog.accept(value_to_submit)
            else:
                dialog.dismiss()

        self._page.once("dialog", handle_prompt)
        with self._page.expect_event(
            "dialog",
            predicate=lambda d: d.type == "alert",
            timeout=self._FOLLOWUP_TIMEOUT_MS,
        ):
            self._prompt_button.click()

        if len(records) != 2:
            raise AssertionError(f"Expected 2 dialogs (prompt + alert), captured {len(records)}")
        return records[0], records[1]
