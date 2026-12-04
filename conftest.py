import os

import pytest
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright

from automation_exercise.utilities.config import DEFAULT_TIMEOUT_MS


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--headed",
        action="store_true",
        default=False,
        help="Run Chromium with a visible browser window.",
    )


@pytest.fixture(scope="session")
def playwright_instance() -> Playwright:
    with sync_playwright() as playwright:
        yield playwright


@pytest.fixture(scope="session")
def browser(
    playwright_instance: Playwright,
    request: pytest.FixtureRequest,
) -> Browser:
    headed = request.config.getoption("--headed") or os.getenv("HEADLESS", "true").lower() in {
        "0",
        "false",
        "no",
    }
    instance = playwright_instance.chromium.launch(headless=not headed)
    yield instance
    instance.close()


@pytest.fixture
def browser_context(browser: Browser) -> BrowserContext:
    context = browser.new_context()
    context.set_default_timeout(DEFAULT_TIMEOUT_MS)
    yield context
    context.close()


@pytest.fixture
def page(browser_context: BrowserContext) -> Page:
    page = browser_context.new_page()
    yield page
    page.close()
