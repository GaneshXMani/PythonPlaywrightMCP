import re
from urllib.parse import urljoin

from playwright.sync_api import Locator, Page, TimeoutError as PlaywrightTimeoutError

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
        self.search_input = page.get_by_placeholder("Search Product")
        self.search_button = page.locator("#submit_search")

    def open(self) -> None:
        self.page.goto(urljoin(BASE_URL, "/products"), wait_until="domcontentloaded")
        self.wait_until_loaded()

    def is_loaded(self) -> bool:
        self.wait_until_loaded()
        return (
            self.page.get_by_role("heading", name="ALL PRODUCTS").is_visible()
            and self.product_cards.count() > 0
        )

    def wait_until_loaded(self) -> None:
        heading = self.page.get_by_role("heading", name="ALL PRODUCTS")
        try:
            heading.wait_for(state="visible")
            self.product_cards.first.wait_for(state="visible")
        except PlaywrightTimeoutError:
            self.page.reload(wait_until="domcontentloaded")
            heading.wait_for(state="visible")
            self.product_cards.first.wait_for(state="visible")

    def get_product_ids(self) -> list[str]:
        return self.product_cards.evaluate_all(
            """cards => cards.flatMap(card =>
                [...card.querySelectorAll('a[href*="/product_details/"]')]
                    .map(link => link.getAttribute('href').split('/').pop())
            )"""
        )

    def get_first_catalog_product(self) -> dict[str, str | int]:
        card = self.product_cards.first
        add_link = card.locator("a.add-to-cart").first
        product_id = add_link.get_attribute("data-product-id")
        name = card.locator(".productinfo p").first.inner_text().strip()
        price_text = card.locator(".productinfo h2").first.inner_text()
        price_digits = re.sub(r"\D", "", price_text)
        if not product_id or not name or not price_digits:
            raise AssertionError("The first catalog product is missing its ID, name, or price.")
        return {"id": product_id, "name": name, "price": int(price_digits)}

    def add_catalog_product_to_cart(self, product_id: str) -> None:
        self.page.locator(f'a.add-to-cart[data-product-id="{product_id}"]').first.click()
        self.added_confirmation.wait_for(state="visible")
        self.view_cart_link.click()

    def open_first_product_not_in_cart(self, existing_product_ids: set[str]) -> str:
        first_available: tuple[Locator, str] | None = None
        for card in self.product_cards.all():
            details_link = card.locator('a[href*="/product_details/"]').first
            href = details_link.get_attribute("href")
            if not href:
                continue
            product_id = href.rstrip("/").split("/")[-1]
            if first_available is None:
                first_available = (details_link, product_id)
            if product_id not in existing_product_ids:
                details_link.click()
                self._wait_for_product_details()
                return product_id
        if first_available is None:
            raise AssertionError("The products catalog contains no product detail links.")
        details_link, product_id = first_available
        details_link.click()
        self._wait_for_product_details()
        return product_id

    def open_product_details(self, product_id: str) -> None:
        self.page.goto(
            urljoin(BASE_URL, f"/product_details/{product_id}"),
            wait_until="domcontentloaded",
        )
        self._wait_for_product_details()

    def _wait_for_product_details(self) -> None:
        try:
            self.product_details.wait_for(state="visible")
        except PlaywrightTimeoutError:
            if "/product_details/" not in self.page.url:
                raise
            self.page.reload(wait_until="domcontentloaded")
            self.product_details.wait_for(state="visible")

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

    def search(self, query: str) -> None:
        self.search_input.fill(query)
        self.search_button.click()
        self.page.get_by_role("heading", name="SEARCHED PRODUCTS").wait_for(
            state="visible"
        )

    def get_visible_product_names(self) -> list[str]:
        return [
            name.strip()
            for name in self.product_cards.locator(".productinfo p").all_inner_texts()
            if name.strip()
        ]

    def set_quantity(self, quantity: int) -> None:
        if quantity < 1:
            raise ValueError("Product quantity must be at least one.")
        self.page.locator("#quantity").fill(str(quantity))
