import allure
from playwright.sync_api import Page

from components.base_component import BaseComponent


class NavbarComponent(BaseComponent):
    """Top navigation bar shared across all UI Testing Playground pages."""

    def __init__(self, page: Page) -> None:
        super().__init__(page, page.locator("nav.navbar"))
        self._brand = self._root.locator("a.navbar-brand")
        self._home_link = self._root.locator("a.nav-link[href='/home']")
        self._resources_link = self._root.locator("a.nav-link[href='/resources']")

    @property
    def brand_text(self) -> str:
        return self._brand.inner_text().strip()

    @allure.step("Navigate to Home via navbar")
    def go_home(self) -> None:
        self._home_link.click()

    @allure.step("Navigate to Resources via navbar")
    def go_resources(self) -> None:
        self._resources_link.click()
