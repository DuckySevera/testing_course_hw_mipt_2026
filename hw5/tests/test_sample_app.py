import allure
import pytest

from data import INVALID_CREDENTIALS_CASES, VALID_CREDENTIALS_CASES, VALID_PASSWORD, Credentials
from pages import PageFactory


@allure.epic("UI Testing Playground")
@allure.feature("Sample App")
class TestSampleApp:
    @pytest.mark.positive
    @pytest.mark.sample_app
    @allure.story("Navigation and initial form state")
    @allure.title("Navigate from Home to Sample App and verify initial logged-out state")
    def test_navigate_to_sample_app_from_home(self, pages: PageFactory) -> None:
        sample_app = pages.home().open().open_sample_app()

        assert sample_app.heading_text == "Sample App"
        assert sample_app.navbar.brand_text == "UITAP"
        assert sample_app.status_text == "User logged out."
        assert sample_app.status_css_class == "text-info"
        assert sample_app.button_text == "Log In"
        sample_app.attach_screenshot("Sample App initial state")

    @pytest.mark.positive
    @pytest.mark.sample_app
    @allure.story("Successful authentication")
    @pytest.mark.parametrize(
        "case_name,credentials",
        VALID_CREDENTIALS_CASES,
        ids=[case[0] for case in VALID_CREDENTIALS_CASES],
    )
    def test_successful_login(
        self,
        pages: PageFactory,
        case_name: str,
        credentials: Credentials,
    ) -> None:
        allure.dynamic.title(f"Login succeeds with valid credentials ({case_name})")

        sample_app = pages.sample_app().open().login(credentials)

        assert sample_app.status_text == f"Welcome, {credentials.username}!"
        assert sample_app.status_css_class == "text-success"
        assert sample_app.button_text == "Log Out"
        sample_app.attach_screenshot(f"Logged in ({case_name})")

    @pytest.mark.positive
    @pytest.mark.sample_app
    @allure.story("Log out flow")
    @allure.title("Log out after successful login restores initial state and clears inputs")
    def test_logout_restores_initial_state(self, pages: PageFactory) -> None:
        credentials = Credentials(username="student", password=VALID_PASSWORD)

        sample_app = pages.sample_app().open().login(credentials)
        assert sample_app.status_text == "Welcome, student!"

        sample_app.logout()

        assert sample_app.status_text == "User logged out."
        assert sample_app.status_css_class == "text-info"
        assert sample_app.button_text == "Log In"
        assert sample_app.username_value == ""
        assert sample_app.password_value == ""
        sample_app.attach_screenshot("After logout")

    @pytest.mark.negative
    @pytest.mark.sample_app
    @allure.story("Rejected authentication")
    @pytest.mark.parametrize(
        "case_name,credentials",
        INVALID_CREDENTIALS_CASES,
        ids=[case[0] for case in INVALID_CREDENTIALS_CASES],
    )
    def test_invalid_login_shows_error(
        self,
        pages: PageFactory,
        case_name: str,
        credentials: Credentials,
    ) -> None:
        allure.dynamic.title(f"Login fails with invalid credentials ({case_name})")

        sample_app = pages.sample_app().open().login(credentials)

        assert sample_app.status_text == "Invalid username/password"
        assert sample_app.status_css_class == "text-danger"
        assert sample_app.button_text == "Log In"
        assert sample_app.username_value == ""
        assert sample_app.password_value == ""
        sample_app.attach_screenshot(f"Login rejected ({case_name})")
