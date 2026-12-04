from automation_exercise.pages.cart_page import CartPage
from automation_exercise.pages.products_page import ProductsPage


def test_products_page_and_list_load(page):
    products = ProductsPage(page)
    products.open()

    assert products.is_loaded(), "The product catalog did not load."
    assert products.product_cards.count() > 0, "No products are listed."


def test_product_details_show_name_and_price(page):
    products = ProductsPage(page)
    products.open()
    assert products.is_loaded(), "The product catalog did not load."

    products.open_first_product_not_in_cart(set())
    assert products.is_product_details_displayed(), "Product details are not visible."
    assert products.get_product_name(), "The product name is empty."
    assert products.get_product_price() > 0, "The product price is invalid."


def test_add_product_to_cart(page, added_product):
    cart = CartPage(page)
    cart.open()
    item = next(
        (item for item in cart.get_items() if item["product_id"] == added_product["id"]),
        None,
    )

    assert item is not None, "The selected product was not added to the cart."
    assert item["name"] == added_product["name"]
    assert item["price"] == added_product["price"]
    assert item["quantity"] == 1


def test_product_search_filters_catalog(page):
    products = ProductsPage(page)
    products.open()
    assert products.is_loaded(), "The product catalog did not load."

    products.search("Blue Top")
    results = products.get_visible_product_names()
    assert results, "The product search returned no results."
    assert all("Blue Top" in name for name in results), (
        f"Search results should only contain Blue Top, got {results!r}."
    )


def test_selected_quantity_is_added_to_cart(page):
    cart = CartPage(page)
    cart.open()
    products = ProductsPage(page)
    products.open()
    assert products.is_loaded(), "The product catalog did not load."
    product = products.get_first_catalog_product()
    product_id = str(product["id"])
    products.open_product_details(product_id)
    name = products.get_product_name()

    products.set_quantity(2)
    products.add_product_to_cart()
    products.view_cart_from_confirmation()
    item = next(
        (item for item in cart.get_items() if item["product_id"] == product_id),
        None,
    )
    assert item is not None, f"{name!r} was not added to the cart."
    assert item["quantity"] == 2, "The cart did not retain the selected quantity."
    cart.remove_product(product_id)
