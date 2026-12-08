from playwright.sync_api import Locator, Page


class BaseComponent:
    """Base class for reusable UI Page Components."""

    def __init__(self, page: Page, root: Locator) -> None:
        self._page = page
        self._root = root

    @property
    def root(self) -> Locator:
        return self._root

    def is_visible(self) -> bool:
        return self._root.is_visible()
