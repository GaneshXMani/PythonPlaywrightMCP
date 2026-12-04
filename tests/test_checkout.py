from automation_exercise.pages.payment_page import PaymentPage


def test_checkout_addresses_and_order_summary(checkout_ready):
    checkout = checkout_ready["checkout"]
    username = checkout_ready["username"]
    product = checkout_ready["product"]

    assert username in checkout.get_delivery_address()
    assert username in checkout.get_billing_address()
    item = next(
        (
            item
            for item in checkout.get_order_items()
            if item["name"] == product["name"]
        ),
        None,
    )
    assert item is not None, "The selected product is missing from the order summary."
    assert item["price"] == product["price"]
    assert item["quantity"] == product["quantity"]
    assert item["total"] == product["total"]
    assert checkout.get_total_amount() >= product["total"]
    assert checkout.is_place_order_available(), "Place Order is not available."


def test_place_order_opens_payment_page(page, checkout_ready):
    checkout_ready["checkout"].open_payment_page()
    payment = PaymentPage(page)

    assert payment.is_displayed(), "Place Order did not navigate to the payment page."
    assert page.url.endswith("/payment")
