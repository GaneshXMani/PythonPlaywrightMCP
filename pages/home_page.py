from playwright.sync_api import Locator, Page

from automation_exercise.utilities.config import BASE_URL


class HomePage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.login_link = page.get_by_role("link", name="Signup / Login")
        self.products_link = page.get_by_role("link", name="Products")
        self.cart_link = page.locator('a[href="/view_cart"]').first
        self.logo = page.get_by_role("img", name="Website for automation practice")
        self.homepage_heading = page.get_by_role(
            "heading",
            name="Full-Fledged practice website for Automation Engineers",
        ).first
        self.logged_in_banner: Locator = page.get_by_text("Logged in as", exact=False)

    def open(self) -> None:
        self.page.goto(BASE_URL, wait_until="domcontentloaded")
        self.homepage_heading.wait_for(state="visible")
        self.logo.wait_for(state="visible")

    def is_loaded(self) -> bool:
        return (
            self.page.title() == "Automation Exercise"
            and self.homepage_heading.is_visible()
        )

    def open_login(self) -> None:
        self.login_link.click()

    def open_products(self) -> None:
        self.products_link.click()

    def open_cart(self) -> None:
        self.cart_link.click()

    def navigation_link(self, name: str) -> Locator:
        return self.page.get_by_role("link", name=name)

    def get_logged_in_username(self) -> str:
        banner = self.logged_in_banner.inner_text().strip()
        return banner.removeprefix("Logged in as").strip()
