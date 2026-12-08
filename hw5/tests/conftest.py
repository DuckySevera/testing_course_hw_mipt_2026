from collections.abc import Iterator

import allure
import pytest
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright

from config import settings
from pages import PageFactory


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]) -> Iterator[None]:
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


@pytest.fixture(scope="session")
def playwright_instance() -> Iterator[Playwright]:
    with sync_playwright() as pw:
        yield pw


@pytest.fixture(scope="session")
def browser(playwright_instance: Playwright) -> Iterator[Browser]:
    browser_launcher = getattr(playwright_instance, settings.browser_name)
    launch_kwargs: dict[str, object] = {"headless": settings.headless}
    if settings.browser_executable:
        launch_kwargs["executable_path"] = settings.browser_executable

    browser = browser_launcher.launch(**launch_kwargs)
    try:
        yield browser
    finally:
        browser.close()


@pytest.fixture
def context(browser: Browser) -> Iterator[BrowserContext]:
    browser_context = browser.new_context(
        viewport={
            "width": settings.viewport_width,
            "height": settings.viewport_height,
        }
    )
    browser_context.set_default_timeout(settings.timeout_ms)
    try:
        yield browser_context
    finally:
        browser_context.close()


@pytest.fixture
def page(context: BrowserContext, request: pytest.FixtureRequest) -> Iterator[Page]:
    browser_page = context.new_page()
    try:
        yield browser_page
    finally:
        call_report = getattr(request.node, "rep_call", None)
        if call_report is not None and call_report.failed:
            allure.attach(
                browser_page.screenshot(full_page=True),
                name="Screenshot on failure",
                attachment_type=allure.attachment_type.PNG,
            )
        browser_page.close()


@pytest.fixture
def pages(page: Page) -> PageFactory:
    return PageFactory(page, settings)
