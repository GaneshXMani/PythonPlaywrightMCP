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


def test_purchase_flow_stops_at_payment_page(page):
    assert LOGIN_EMAIL and LOGIN_PASSWORD, (
        "Set AUTOMATION_EXERCISE_EMAIL and AUTOMATION_EXERCISE_PASSWORD "
        "before running the end-to-end test."
    )

    home = HomePage(page)
    home.open()
    assert home.is_loaded(), "The Automation Exercise homepage did not load."

    home.open_login()
    login = LoginPage(page)
    assert login.is_displayed(), "The Login to your account form is not displayed."
    login.login(LOGIN_EMAIL, LOGIN_PASSWORD)
    login.wait_for_login_result()
    username = home.get_logged_in_username()
    assert username, "Login succeeded, but the navigation bar has no username."
    if EXPECTED_USERNAME:
        assert username == EXPECTED_USERNAME, (
            f"Expected logged-in username {EXPECTED_USERNAME!r}, got {username!r}."
        )

    home.open_cart()
    cart = CartPage(page)
    assert cart.is_displayed(), "The shopping cart page did not load."
    existing_product_ids = cart.get_product_ids()

    products = ProductsPage(page)
    products.open()
    assert products.is_loaded(), "The products catalog did not load."
    selected_product_id = products.open_first_product_not_in_cart(existing_product_ids)
    assert products.is_product_details_displayed(), "Product details are not displayed."
    selected_product_name = products.get_product_name()
    selected_product_price = products.get_product_price()
    assert selected_product_name, "The selected product has no name."
    assert selected_product_price > 0, "The selected product has an invalid price."

    products.add_product_to_cart()
    products.view_cart_from_confirmation()
    assert cart.is_displayed(), "The cart did not open after adding the product."
    cart_items = cart.get_items()
    selected_cart_item = next(
        (item for item in cart_items if item["product_id"] == selected_product_id),
        None,
    )
    assert selected_cart_item is not None, (
        f"{selected_product_name!r} was not found in the shopping cart."
    )
    assert selected_cart_item["name"] == selected_product_name, (
        "The product name in the cart does not match the selected product."
    )
    assert selected_cart_item["price"] == selected_product_price, (
        "The cart product price does not match the product details page."
    )
    assert selected_cart_item["quantity"] == 1, (
        f"Expected one unit of the newly selected product, got "
        f"{selected_cart_item['quantity']}."
    )
    assert selected_cart_item["total"] == selected_product_price, (
        "The cart line total is incorrect for the selected product."
    )

    cart.proceed_to_checkout()
    checkout = CheckoutPage(page)
    assert checkout.is_displayed(), "The checkout page did not load."
    delivery_address = checkout.get_delivery_address()
    billing_address = checkout.get_billing_address()
    assert delivery_address, "The delivery address is missing from checkout."
    assert billing_address, "The billing address is missing from checkout."
    assert username in delivery_address, (
        "The delivery address does not belong to the logged-in account."
    )
    assert username in billing_address, (
        "The billing address does not belong to the logged-in account."
    )

    checkout_items = checkout.get_order_items()
    checkout_selected_item = next(
        (
            item
            for item in checkout_items
            if item["name"] == selected_product_name
        ),
        None,
    )
    assert checkout_selected_item is not None, (
        f"{selected_product_name!r} is missing from the checkout order."
    )
    assert checkout_selected_item["price"] == selected_product_price
    assert checkout_selected_item["quantity"] == 1
    assert checkout_selected_item["total"] == selected_product_price
    expected_order_total = sum(int(item["total"]) for item in checkout_items)
    assert checkout.get_total_amount() == expected_order_total, (
        "The checkout total does not equal the sum of the cart line totals."
    )

    checkout.open_payment_page()
    payment = PaymentPage(page)
    assert payment.is_displayed(), "The payment page did not load."
    for field_name, field in payment.required_fields().items():
        assert field.is_visible(), f"Required payment field {field_name!r} is missing."
        assert not field.input_value(), (
            f"The payment field {field_name!r} should remain empty."
        )
    assert page.url.endswith("/payment"), "The workflow should stop on the payment page."
