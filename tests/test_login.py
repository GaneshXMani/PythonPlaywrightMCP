from automation_exercise.pages.home_page import HomePage
from automation_exercise.pages.login_page import LoginPage
from automation_exercise.utilities.config import LOGIN_EMAIL, LOGIN_PASSWORD


def test_login_page_loads(page):
    home = HomePage(page)
    home.open()
    home.open_login()

    login = LoginPage(page)
    assert login.is_displayed(), "The login form is not displayed."


def test_valid_login_displays_username(page, authenticated_user):
    assert authenticated_user, "The authenticated username should be available."
    assert HomePage(page).get_logged_in_username() == authenticated_user


def test_invalid_login_displays_error(page):
    assert LOGIN_EMAIL, (
        "Set AUTOMATION_EXERCISE_EMAIL to a valid account email for this test."
    )
    home = HomePage(page)
    home.open()
    home.open_login()

    login = LoginPage(page)
    login.login(LOGIN_EMAIL, "invalid-password-for-test")
    error = login.wait_for_error()
    assert "incorrect" in error.lower(), (
        f"Expected an invalid-credentials message, received {error!r}."
    )
