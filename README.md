# Automation Exercise purchase workflow

Python, Playwright, and pytest page-object-model automation for the
Automation Exercise storefront. The end-to-end test logs in, adds an item that
is not already in the account's cart, checks the cart and checkout totals, and
stops on the payment page without entering card details or submitting payment.

## Setup

From this directory, install dependencies and the Chromium browser:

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
name. Run headless or headed:

```powershell
python -m pytest -v -s
python -m pytest -v -s --headed
```

`HEADLESS=false` is also supported for headed execution. Browser, context, and
page fixtures manage their own cleanup. The test deliberately does not enter
payment details or activate **Pay and Confirm Order**.

## Page objects

- `HomePage`: homepage verification and primary navigation.
- `LoginPage`: login form interaction and useful login failure messages.
- `ProductsPage`: catalog selection, product details, and add-to-cart modal.
- `CartPage`: cart contents and line-item values.
- `CheckoutPage`: addresses, reviewed items, total, and transition to payment.
- `PaymentPage`: required payment-field visibility checks only.
