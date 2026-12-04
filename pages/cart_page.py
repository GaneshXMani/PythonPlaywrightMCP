import re

from playwright.sync_api import Locator, Page

from automation_exercise.utilities.config import BASE_URL


class CartPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.cart_rows: Locator = page.locator("#cart_info_table tbody tr")
        self.proceed_to_checkout_button = page.get_by_text(
            "Proceed To Checkout",
            exact=True,
        )

    def open(self) -> None:
        self.page.goto(f"{BASE_URL}/view_cart", wait_until="domcontentloaded")

    def is_displayed(self) -> bool:
        heading = self.page.get_by_text("Shopping Cart", exact=False)
        heading.wait_for(state="visible")
        return self.page.url.endswith("/view_cart") and heading.is_visible()

    def get_product_ids(self) -> set[str]:
        return set(
            self.cart_rows.evaluate_all(
                """rows => rows.map(row => {
                    const image = row.querySelector('.cart_product img');
                    const match = image?.getAttribute('src')?.match(/get_product_picture\\/(\\d+)/);
                    return match ? match[1] : null;
                }).filter(Boolean)"""
            )
        )

    def get_items(self) -> list[dict[str, str | int]]:
        items: list[dict[str, str | int]] = []
        for row in self.cart_rows.all():
            image_src = row.locator(".cart_product img").get_attribute("src") or ""
            match = re.search(r"get_product_picture/(\d+)", image_src)
            items.append(
                {
                    "product_id": match.group(1) if match else "",
                    "name": row.locator(".cart_description h4 a").inner_text().strip(),
                    "price": self._amount(row.locator(".cart_price p").inner_text()),
                    "quantity": int(row.locator(".cart_quantity button").inner_text()),
                    "total": self._amount(row.locator(".cart_total p").inner_text()),
                }
            )
        return items

    @staticmethod
    def _amount(text: str) -> int:
        digits = re.sub(r"\D", "", text)
        if not digits:
            raise AssertionError(f"Could not read amount from {text!r}")
        return int(digits)

    def proceed_to_checkout(self) -> None:
        self.proceed_to_checkout_button.click()

    def remove_product(self, product_id: str) -> None:
        row = self.page.locator(f"#product-{product_id}")
        row.locator(".cart_delete a").click()
        row.wait_for(state="detached")

    def is_empty(self) -> bool:
        empty_message = self.page.get_by_text(
            "Cart is empty! Click here to buy products.",
            exact=False,
        )
        empty_message.wait_for(state="visible")
        return empty_message.is_visible()
