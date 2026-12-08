from typing import Self

import allure
from playwright.sync_api import Page

from components.navbar import NavbarComponent
from config.settings import Settings, settings


class BasePage:
    """Base Page Object encapsulating shared browser operations and Allure reporting."""

    PATH: str = "/"

    def __init__(self, page: Page, config: Settings = settings) -> None:
        self._page = page
        self._config = config
        self.navbar = NavbarComponent(page)

    @property
    def page(self) -> Page:
        return self._page

    @property
    def url(self) -> str:
        return f"{self._config.base_url}{self.PATH}"

    @property
    def heading_text(self) -> str:
        return self._page.locator("section h3").first.inner_text().strip()

    @allure.step("Open page")
    def open(self) -> Self:
        self._page.goto(self.url, wait_until="domcontentloaded")
        return self

    @allure.step("Reload current page")
    def reload(self) -> Self:
        self._page.reload(wait_until="domcontentloaded")
        return self

    def attach_screenshot(self, name: str = "Page screenshot") -> Self:
        png = self._page.screenshot(full_page=True)
        allure.attach(png, name=name, attachment_type=allure.attachment_type.PNG)
        return self
