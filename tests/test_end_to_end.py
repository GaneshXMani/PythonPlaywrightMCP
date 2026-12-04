from automation_exercise.pages.cart_page import CartPage
from automation_exercise.pages.checkout_page import CheckoutPage
from automation_exercise.pages.home_page import HomePage
from automation_exercise.pages.login_page import LoginPage
from automation_exercise.pages.payment_page import PaymentPage
from automation_exercise.pages.products_page import ProductsPage
from automation_exercise.utilities.config import (
    EXPECTED_USERNAME,
    LOGIN_EMAIL,
    LOGIN_PASSWORD,
)


def test_complete_purchase_journey_stops_at_payment(page):
    assert LOGIN_EMAIL and LOGIN_PASSWORD, (
        "Set AUTOMATION_EXERCISE_EMAIL and AUTOMATION_EXERCISE_PASSWORD "
        "before running the end-to-end test."
    )

    home = HomePage(page)
    home.open()
    assert home.is_loaded(), "The homepage did not load."

    home.open_login()
    login = LoginPage(page)
    assert login.is_displayed(), "The login page did not load."
    login.login(LOGIN_EMAIL, LOGIN_PASSWORD)
    login.wait_for_login_result()
    username = home.get_logged_in_username()
    assert username, "Successful login did not display a username."
    if EXPECTED_USERNAME:
        assert username == EXPECTED_USERNAME

    home.open_cart()
    cart = CartPage(page)
    assert cart.is_displayed(), "The cart page did not load."
    existing_product_ids = cart.get_product_ids()
    existing_quantities = {
        str(item["product_id"]): int(item["quantity"])
        for item in cart.get_items()
    }

    home.open_products()
    products = ProductsPage(page)
    assert products.is_loaded(), "The products page did not load."
    product_id = products.open_first_product_not_in_cart(existing_product_ids)
    product_name = products.get_product_name()
    product_price = products.get_product_price()
    previous_quantity = existing_quantities.get(product_id, 0)
    assert products.is_product_details_displayed()
    assert product_name and product_price > 0

    products.add_product_to_cart()
    products.view_cart_from_confirmation()
    cart_item = next(
        (
            item
            for item in cart.get_items()
            if item["product_id"] == product_id
        ),
        None,
    )
    assert cart_item is not None, f"{product_name!r} is missing from the cart."
    assert cart_item["name"] == product_name
    assert cart_item["price"] == product_price
    expected_quantity = previous_quantity + 1
    assert cart_item["quantity"] == expected_quantity
    assert cart_item["total"] == product_price * expected_quantity

    cart.proceed_to_checkout()
    checkout = CheckoutPage(page)
    assert checkout.is_displayed(), "The checkout page did not load."
    assert username in checkout.get_delivery_address()
    assert username in checkout.get_billing_address()
    order_item = next(
        (
            item
            for item in checkout.get_order_items()
            if item["name"] == product_name
        ),
        None,
    )
    assert order_item is not None, f"{product_name!r} is missing from checkout."
    assert order_item["price"] == product_price
    assert order_item["quantity"] == expected_quantity
    assert order_item["total"] == product_price * expected_quantity
    assert checkout.get_total_amount() == sum(
        int(item["total"]) for item in checkout.get_order_items()
    )

    checkout.open_payment_page()
    payment = PaymentPage(page)
    assert payment.is_displayed(), "The payment page did not load."
    for field_name, field in payment.required_fields().items():
        assert field.is_visible(), f"The {field_name} field is missing."
        assert field.is_enabled(), f"The {field_name} field is disabled."
        assert not field.input_value(), f"The {field_name} field must remain empty."
    assert page.url.endswith("/payment")
