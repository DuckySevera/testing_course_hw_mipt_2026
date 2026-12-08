from typing import Self

import allure
from playwright.sync_api import Page

from config.settings import Settings, settings
from data.models import Credentials
from pages.base_page import BasePage


class SampleAppPage(BasePage):
    """Page Object for /sampleapp (login form with dynamic input IDs)."""

    PATH = "/sampleapp"

    def __init__(self, page: Page, config: Settings = settings) -> None:
        super().__init__(page, config)
        # Input element IDs are randomized via guid() on load; use stable name attributes.
        self._username_input = page.locator("input[name='UserName']")
        self._password_input = page.locator("input[name='Password']")
        self._login_button = page.locator("#login")
        self._status_label = page.locator("#loginstatus")

    @property
    def status_text(self) -> str:
        return self._status_label.inner_text().strip()

    @property
    def status_css_class(self) -> str:
        return (self._status_label.get_attribute("class") or "").strip()

    @property
    def button_text(self) -> str:
        return self._login_button.inner_text().strip()

    @property
    def username_value(self) -> str:
        return self._username_input.input_value()

    @property
    def password_value(self) -> str:
        return self._password_input.input_value()

    def login(self, credentials: Credentials) -> Self:
        with allure.step(f"Submit login form as '{credentials.username}'"):
            self._username_input.fill(credentials.username)
            self._password_input.fill(credentials.password)
            self._login_button.click()
        return self

    @allure.step("Click 'Log Out' button")
    def logout(self) -> Self:
        self._login_button.click()
        return self
