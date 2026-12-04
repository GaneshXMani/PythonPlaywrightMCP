from automation_exercise.pages.home_page import HomePage
from automation_exercise.pages.products_page import ProductsPage


def test_homepage_loads(page):
    home = HomePage(page)
    home.open()

    assert home.is_loaded(), "The Automation Exercise homepage did not load."


def test_website_logo_is_visible(page):
    home = HomePage(page)
    home.open()

    assert home.logo.is_visible(), "The website logo is not visible."


def test_primary_navigation_elements_are_visible(page):
    home = HomePage(page)
    home.open()

    for link_name in ("Home", "Products", "Cart", "Signup / Login"):
        assert home.navigation_link(link_name).is_visible(), (
            f"The {link_name!r} navigation link is missing."
        )


def test_products_and_cart_navigation(page):
    home = HomePage(page)
    home.open()
    home.open_products()
    assert page.url.endswith("/products"), "Products navigation did not open the catalog."
    assert ProductsPage(page).is_loaded(), "The product catalog did not load."

    home.open_cart()
    assert page.url.endswith("/view_cart"), "Cart navigation did not open the cart."
