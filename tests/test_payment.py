from automation_exercise.pages.payment_page import PaymentPage


def test_payment_fields_are_visible_enabled_and_empty(page, checkout_ready):
    checkout_ready["checkout"].open_payment_page()
    payment = PaymentPage(page)
    assert payment.is_displayed(), "The payment page did not load."

    for field_name, field in payment.required_fields().items():
        assert field.is_visible(), f"The {field_name} field is not visible."
        assert field.is_enabled(), f"The {field_name} field is disabled."
        assert field.input_value() == "", (
            f"The {field_name} field must remain empty; payment is not being submitted."
        )
    assert page.url.endswith("/payment"), "The test should stop on the payment page."
