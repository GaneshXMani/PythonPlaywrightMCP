from playwright.sync_api import Locator, Page


class PaymentPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.name_on_card = page.locator('input[name="name_on_card"]')
        self.card_number = page.locator('input[name="card_number"]')
        self.cvc = page.locator('input[name="cvc"]')
        self.expiration_month = page.get_by_placeholder("MM")
        self.expiration_year = page.get_by_placeholder("YYYY")

    def is_displayed(self) -> bool:
        heading = self.page.get_by_role("heading", name="Payment")
        heading.wait_for(state="visible")
        return heading.is_visible()

    def required_fields(self) -> dict[str, Locator]:
        return {
            "Name on Card": self.name_on_card,
            "Card Number": self.card_number,
            "CVC": self.cvc,
            "Expiration Month": self.expiration_month,
            "Expiration Year": self.expiration_year,
        }
