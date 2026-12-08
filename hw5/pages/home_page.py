from typing import TYPE_CHECKING

import allure
from playwright.sync_api import Page

from config.settings import Settings, settings
from pages.base_page import BasePage

if TYPE_CHECKING:
    from pages.alerts_page import AlertsPage
    from pages.dynamic_table_page import DynamicTablePage
    from pages.sample_app_page import SampleAppPage


class HomePage(BasePage):
    """Home page of UI Testing Playground with navigation to challenge pages."""

    PATH = "/home"

    def __init__(self, page: Page, config: Settings = settings) -> None:
        super().__init__(page, config)
        self._sample_app_link = page.locator("a[href='/sampleapp']")
        self._dynamic_table_link = page.locator("a[href='/dynamictable']")
        self._alerts_link = page.locator("a[href='/alerts']")

    @allure.step("Open 'Sample App' challenge from Home page")
    def open_sample_app(self) -> "SampleAppPage":
        from pages.sample_app_page import SampleAppPage

        self._sample_app_link.click()
        return SampleAppPage(self._page, self._config)

    @allure.step("Open 'Dynamic Table' challenge from Home page")
    def open_dynamic_table(self) -> "DynamicTablePage":
        from pages.dynamic_table_page import DynamicTablePage

        self._dynamic_table_link.click()
        return DynamicTablePage(self._page, self._config)

    @allure.step("Open 'Alerts' challenge from Home page")
    def open_alerts(self) -> "AlertsPage":
        from pages.alerts_page import AlertsPage

        self._alerts_link.click()
        return AlertsPage(self._page, self._config)
