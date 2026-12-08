from playwright.sync_api import Page

from config.settings import Settings, settings
from pages.alerts_page import AlertsPage
from pages.base_page import BasePage
from pages.dynamic_table_page import DynamicTablePage
from pages.home_page import HomePage
from pages.sample_app_page import SampleAppPage


class PageFactory:
    """Page Factory & Registry providing typed access and dynamic lookup for Page Objects."""

    _REGISTRY: dict[str, type[BasePage]] = {
        "home": HomePage,
        "sample_app": SampleAppPage,
        "dynamic_table": DynamicTablePage,
        "alerts": AlertsPage,
    }

    def __init__(self, page: Page, config: Settings = settings) -> None:
        self._page = page
        self._config = config

    def get(self, page_name: str) -> BasePage:
        page_cls = self._REGISTRY.get(page_name)
        if page_cls is None:
            available = ", ".join(sorted(self._REGISTRY))
            raise KeyError(f"Unknown page '{page_name}'. Available pages: {available}")
        return page_cls(self._page, self._config)

    def open(self, page_name: str) -> BasePage:
        return self.get(page_name).open()

    def home(self) -> HomePage:
        return HomePage(self._page, self._config)

    def sample_app(self) -> SampleAppPage:
        return SampleAppPage(self._page, self._config)

    def dynamic_table(self) -> DynamicTablePage:
        return DynamicTablePage(self._page, self._config)

    def alerts(self) -> AlertsPage:
        return AlertsPage(self._page, self._config)
