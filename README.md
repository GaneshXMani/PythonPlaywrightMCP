# Automation Exercise purchase workflow

Python, Playwright, and pytest page-object-model automation for the
Automation Exercise storefront. The suite has separate test modules for the
homepage, login, products, cart, checkout, and payment, plus a dedicated
end-to-end purchase journey. The end-to-end test stops on the payment page
without entering card details or submitting payment.

## Setup

Run commands from this `automation_exercise` directory. Install dependencies
and Chromium into the Python environment you use for pytest:

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
```

Set the login credentials in the current PowerShell session; they are not stored
in the source tree:

```powershell
$env:AUTOMATION_EXERCISE_EMAIL = "your-account@example.com"
$env:AUTOMATION_EXERCISE_PASSWORD = "your-password"
```

Optionally set `AUTOMATION_EXERCISE_USERNAME` to assert the displayed account
name. Run the full suite, each functional area, or just E2E:

```powershell
python -m pytest -v -s
python -m pytest -v -s --headed
python -m pytest tests/test_login.py -v -s
python -m pytest tests/test_cart.py -v -s
python -m pytest tests/test_end_to_end.py -v -s
```

Add `--headed` to any command to show Chromium; `HEADLESS=false` is also
supported. Each test gets a fresh browser context. Product and cart tests use
that isolated context and clean up their test item. Authenticated checkout
tests reuse existing account cart contents when available. The E2E journey
may add or increment an item in the account cart, and deliberately does not
enter payment details or activate **Pay and Confirm Order**.

## Test modules

- `test_home_page.py`: homepage, logo, navigation, and navigation destinations.
- `test_login.py`: login page, valid login, displayed username, and invalid login.
- `test_products.py`: catalog, detail data, add-to-cart, search, and quantity.
- `test_cart.py`: empty cart, item details, and product removal.
- `test_checkout.py`: checkout addresses, order summary, and Place Order navigation.
- `test_payment.py`: payment-field visibility, enabled state, and empty values.
- `test_end_to_end.py`: full purchase flow stopping at payment.

## Page objects

- `HomePage`: homepage verification and primary navigation.
- `LoginPage`: login form interaction and useful login failure messages.
- `ProductsPage`: catalog selection, product details, and add-to-cart modal.
- `CartPage`: cart contents and line-item values.
- `CheckoutPage`: addresses, reviewed items, total, and transition to payment.
- `PaymentPage`: required payment-field visibility checks only.
