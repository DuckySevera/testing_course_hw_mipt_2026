import allure
from playwright.sync_api import Page

from components.dynamic_table import DynamicTableComponent
from config.settings import Settings, settings
from pages.base_page import BasePage


class DynamicTablePage(BasePage):
    """Page Object for /dynamictable combining DynamicTableComponent and summary label."""

    PATH = "/dynamictable"

    def __init__(self, page: Page, config: Settings = settings) -> None:
        super().__init__(page, config)
        self.table = DynamicTableComponent(page)
        self._warning_label = page.locator("p.bg-warning")

    @allure.step("Read yellow warning label text")
    def get_warning_label_text(self) -> str:
        return self._warning_label.inner_text().strip()

    @allure.step("Extract Chrome CPU value from yellow warning label")
    def get_expected_chrome_cpu(self) -> str:
        label_text = self.get_warning_label_text()
        prefix = "Chrome CPU:"
        if not label_text.startswith(prefix):
            raise AssertionError(f"Unexpected warning label format: {label_text!r}")
        return label_text.removeprefix(prefix).strip()

    @allure.step("Extract Chrome CPU value from dynamic table")
    def get_chrome_cpu_from_table(self) -> str:
        return self.table.get_cell_value(process_name="Chrome", column_name="CPU")
