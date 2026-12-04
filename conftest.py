import os

import pytest
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright

from automation_exercise.pages.cart_page import CartPage
from automation_exercise.pages.checkout_page import CheckoutPage
from automation_exercise.pages.home_page import HomePage
from automation_exercise.pages.login_page import LoginPage
from automation_exercise.pages.products_page import ProductsPage
from automation_exercise.utilities.config import DEFAULT_TIMEOUT_MS
from automation_exercise.utilities.config import LOGIN_EMAIL, LOGIN_PASSWORD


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


@pytest.fixture
def authenticated_user(page: Page) -> str:
    if not LOGIN_EMAIL or not LOGIN_PASSWORD:
        pytest.fail(
            "Set AUTOMATION_EXERCISE_EMAIL and AUTOMATION_EXERCISE_PASSWORD "
            "before running authenticated tests."
        )
    home = HomePage(page)
    home.open()
    home.open_login()
    login = LoginPage(page)
    login.login(LOGIN_EMAIL, LOGIN_PASSWORD)
    login.wait_for_login_result()
    username = home.get_logged_in_username()
    assert username, "Login succeeded, but the navigation bar has no username."
    return username


@pytest.fixture
def added_product(page: Page):
    cart = CartPage(page)
    cart.open()
    products = ProductsPage(page)
    products.open()
    assert products.is_loaded(), "The products catalog did not load."
    product = products.get_first_catalog_product()
    product_id = str(product["id"])
    products.add_catalog_product_to_cart(product_id)
    yield product

    cart.open()
    if product_id in cart.get_product_ids():
        cart.remove_product(product_id)


@pytest.fixture
def checkout_ready(page: Page, authenticated_user: str):
    cart = CartPage(page)
    cart.open()
    existing_items = cart.get_items()
    created_product_id = None

    if existing_items:
        selected_item = existing_items[0]
        product = {
            "id": selected_item["product_id"],
            "name": selected_item["name"],
            "price": selected_item["price"],
            "quantity": selected_item["quantity"],
            "total": selected_item["total"],
        }
    else:
        products = ProductsPage(page)
        products.open()
        assert products.is_loaded(), "The products catalog did not load."
        product = products.get_first_catalog_product()
        created_product_id = str(product["id"])
        product["quantity"] = 1
        product["total"] = product["price"]
        products.add_catalog_product_to_cart(created_product_id)
        cart.open()

    cart.proceed_to_checkout()
    checkout = CheckoutPage(page)
    assert checkout.is_displayed(), "The checkout page did not load."
    yield {
        "product": product,
        "username": authenticated_user,
        "checkout": checkout,
    }
    if created_product_id is not None:
        cart.open()
        if created_product_id in cart.get_product_ids():
            cart.remove_product(created_product_id)
