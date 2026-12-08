import allure
import pytest

from data import (
    CONFIRM_SCENARIOS,
    EXPECTED_ALERT_MESSAGE,
    EXPECTED_CONFIRM_MESSAGE,
    EXPECTED_PROMPT_MESSAGE,
    PROMPT_SCENARIOS,
    ConfirmScenario,
    PromptScenario,
)
from pages import PageFactory


@allure.epic("UI Testing Playground")
@allure.feature("Alerts")
class TestAlerts:
    @pytest.mark.positive
    @pytest.mark.alerts
    @allure.story("Simple alert dialog")
    @allure.title("Alert button opens native alert with expected working-day message")
    def test_simple_alert_dialog(self, pages: PageFactory) -> None:
        alerts_page = pages.home().open().open_alerts()

        assert alerts_page.heading_text == "Alerts"
        alert_dialog = alerts_page.trigger_alert()

        assert alert_dialog.dialog_type == "alert"
        assert alert_dialog.message == EXPECTED_ALERT_MESSAGE
        alerts_page.attach_screenshot("Alerts page after alert dialog")

    @pytest.mark.positive
    @pytest.mark.alerts
    @allure.story("Confirm dialog accept and dismiss")
    @pytest.mark.parametrize(
        "scenario",
        CONFIRM_SCENARIOS,
        ids=[scenario.name for scenario in CONFIRM_SCENARIOS],
    )
    def test_confirm_dialog_and_followup(
        self,
        pages: PageFactory,
        scenario: ConfirmScenario,
    ) -> None:
        allure.dynamic.title(f"Confirm dialog produces expected follow-up alert ({scenario.name})")
        alerts_page = pages.alerts().open()

        confirm_dialog, followup_dialog = alerts_page.trigger_confirm(accept=scenario.accept)

        assert confirm_dialog.dialog_type == "confirm"
        assert confirm_dialog.message == EXPECTED_CONFIRM_MESSAGE
        assert followup_dialog.dialog_type == "alert"
        assert followup_dialog.message == scenario.expected_followup_message

    @pytest.mark.positive
    @pytest.mark.alerts
    @allure.story("Prompt dialog input and cancellation")
    @pytest.mark.parametrize(
        "scenario",
        PROMPT_SCENARIOS,
        ids=[scenario.name for scenario in PROMPT_SCENARIOS],
    )
    def test_prompt_dialog_and_followup(
        self,
        pages: PageFactory,
        scenario: PromptScenario,
    ) -> None:
        allure.dynamic.title(f"Prompt dialog produces expected follow-up alert ({scenario.name})")
        alerts_page = pages.alerts().open()

        prompt_dialog, followup_dialog = alerts_page.trigger_prompt(
            accept=scenario.accept,
            input_value=scenario.input_value,
        )

        assert prompt_dialog.dialog_type == "prompt"
        assert prompt_dialog.message == EXPECTED_PROMPT_MESSAGE
        assert followup_dialog.dialog_type == "alert"
        assert followup_dialog.message == scenario.expected_followup_message

    @pytest.mark.positive
    @pytest.mark.alerts
    @allure.story("Complete challenge scenario")
    @allure.title("Execute full Alerts scenario: Alert, Confirm OK, and Prompt with non-default value")
    def test_full_alerts_scenario_sequence(self, pages: PageFactory) -> None:
        alerts_page = pages.alerts().open()

        alert_dialog = alerts_page.trigger_alert()
        assert alert_dialog.message == EXPECTED_ALERT_MESSAGE

        _, confirm_followup = alerts_page.trigger_confirm(accept=True)
        assert confirm_followup.message == "Yes"

        _, prompt_followup = alerts_page.trigger_prompt(accept=True, input_value="dogs")
        assert prompt_followup.message == "User value: dogs"
        alerts_page.attach_screenshot("Alerts page after full scenario")
