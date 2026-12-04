import re
from urllib.parse import urljoin

from playwright.sync_api import Page

from automation_exercise.utilities.config import BASE_URL


class ProductsPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.product_cards = page.locator(".product-image-wrapper")
        self.product_details = page.locator(".product-information")
        self.add_to_cart_button = page.get_by_role("button", name="Add to cart")
        self.added_confirmation = page.get_by_text(
            "Your product has been added to cart.",
            exact=True,
        )
        self.view_cart_link = page.get_by_role("link", name="View Cart")

    def open(self) -> None:
        self.page.goto(urljoin(BASE_URL, "/products"), wait_until="domcontentloaded")

    def is_loaded(self) -> bool:
        heading = self.page.get_by_role("heading", name="ALL PRODUCTS")
        heading.wait_for(state="visible")
        self.product_cards.first.wait_for(state="visible")
        return heading.is_visible() and self.product_cards.count() > 0

    def get_product_ids(self) -> list[str]:
        return self.product_cards.evaluate_all(
            """cards => cards.flatMap(card =>
                [...card.querySelectorAll('a[href*="/product_details/"]')]
                    .map(link => link.getAttribute('href').split('/').pop())
            )"""
        )

    def open_first_product_not_in_cart(self, existing_product_ids: set[str]) -> str:
        for card in self.product_cards.all():
            details_link = card.locator('a[href*="/product_details/"]').first
            href = details_link.get_attribute("href")
            if not href:
                continue
            product_id = href.rstrip("/").split("/")[-1]
            if product_id not in existing_product_ids:
                details_link.click()
                self.product_details.wait_for(state="visible")
                return product_id
        raise AssertionError(
            "No catalog product is available that is not already in the cart."
        )

    def get_product_name(self) -> str:
        return self.product_details.locator("h2").inner_text().strip()

    def get_product_price(self) -> int:
        price_text = self.product_details.locator("span span").inner_text()
        digits = re.sub(r"\D", "", price_text)
        if not digits:
            raise AssertionError(f"Product price could not be read: {price_text!r}")
        return int(digits)

    def is_product_details_displayed(self) -> bool:
        return self.product_details.is_visible()

    def add_product_to_cart(self) -> None:
        self.add_to_cart_button.click()
        self.added_confirmation.wait_for(state="visible")

    def view_cart_from_confirmation(self) -> None:
        self.view_cart_link.click()
