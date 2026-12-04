import re

from playwright.sync_api import Locator, Page


class CheckoutPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.delivery_address: Locator = page.locator("#address_delivery")
        self.billing_address: Locator = page.locator("#address_invoice")
        self.order_rows: Locator = page.locator('tr[id^="product-"]')
        self.place_order_button = page.get_by_role("link", name="Place Order")
        self.total_amount = page.locator(".cart_total_price").last

    def is_displayed(self) -> bool:
        heading = self.page.get_by_text("Address Details", exact=True)
        heading.wait_for(state="visible")
        return self.page.url.endswith("/checkout") and heading.is_visible()

    def get_delivery_address(self) -> str:
        return self.delivery_address.inner_text().strip()

    def get_billing_address(self) -> str:
        return self.billing_address.inner_text().strip()

    def get_order_items(self) -> list[dict[str, str | int]]:
        items: list[dict[str, str | int]] = []
        for row in self.order_rows.all():
            name = row.locator(".cart_description h4 a").inner_text().strip()
            price = self._amount(row.locator(".cart_price p").inner_text())
            quantity = int(row.locator(".cart_quantity button").inner_text())
            total = self._amount(row.locator(".cart_total p").inner_text())
            items.append(
                {
                    "name": name,
                    "price": price,
                    "quantity": quantity,
                    "total": total,
                }
            )
        return items

    def get_total_amount(self) -> int:
        return self._amount(self.total_amount.inner_text())

    def is_place_order_available(self) -> bool:
        return self.place_order_button.is_visible() and self.place_order_button.is_enabled()

    def open_payment_page(self) -> None:
        self.place_order_button.click()
        self.page.wait_for_url("**/payment", wait_until="domcontentloaded")

    @staticmethod
    def _amount(text: str) -> int:
        digits = re.sub(r"\D", "", text)
        if not digits:
            raise AssertionError(f"Could not read amount from {text!r}")
        return int(digits)
