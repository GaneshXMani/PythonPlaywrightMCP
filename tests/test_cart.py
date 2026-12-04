from automation_exercise.pages.cart_page import CartPage


def test_empty_cart_behavior(page):
    cart = CartPage(page)
    cart.open()

    assert cart.is_displayed(), "The cart page did not load."
    assert cart.is_empty(), "A new browser session should have an empty cart."


def test_cart_shows_product_name_price_and_quantity(page, added_product):
    cart = CartPage(page)
    cart.open()
    item = next(
        (item for item in cart.get_items() if item["product_id"] == added_product["id"]),
        None,
    )

    assert item is not None, "The selected product is missing from the cart."
    assert item["name"] == added_product["name"]
    assert item["price"] == added_product["price"]
    assert item["quantity"] == 1
    assert item["total"] == added_product["price"]


def test_remove_product_from_cart(page, added_product):
    cart = CartPage(page)
    cart.open()
    assert added_product["id"] in cart.get_product_ids()

    cart.remove_product(str(added_product["id"]))

    assert added_product["id"] not in cart.get_product_ids()
    assert cart.is_empty(), "The cart should display its empty state after removal."
