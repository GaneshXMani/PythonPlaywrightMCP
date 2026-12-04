from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError


class LoginPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.login_form = page.locator('form[action="/login"]')
        self.email_input = self.login_form.get_by_placeholder("Email Address")
        self.password_input = self.login_form.get_by_placeholder("Password")
        self.login_button = self.login_form.get_by_role("button", name="Login")
        self.error_message = self.login_form.locator("p")

    def is_displayed(self) -> bool:
        heading = self.page.get_by_role("heading", name="Login to your account")
        heading.wait_for(state="visible")
        return heading.is_visible()

    def login(self, email: str, password: str) -> None:
        self.email_input.fill(email)
        self.password_input.fill(password)
        self.login_button.click()

    def wait_for_login_result(self, timeout: int = 10_000) -> None:
        try:
            self.page.get_by_text("Logged in as", exact=False).wait_for(
                state="visible",
                timeout=timeout,
            )
        except PlaywrightTimeoutError as exc:
            message = self.error_message.inner_text().strip() if self.error_message.count() else ""
            detail = message or "No login error was displayed."
            raise AssertionError(f"Login failed: {detail}") from exc

    def get_error_message(self) -> str:
        return self.error_message.inner_text().strip() if self.error_message.count() else ""

    def wait_for_error(self, timeout: int = 10_000) -> str:
        self.error_message.wait_for(state="visible", timeout=timeout)
        return self.get_error_message()
