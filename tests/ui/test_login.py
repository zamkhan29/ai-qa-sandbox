import os

from playwright.sync_api import Page, expect

from tests.ui.pages.login_page import LoginPage


def test_login(page: Page) -> None:
    login_url = os.getenv(
        "LOGIN_URL",
        "https://the-internet.herokuapp.com/login",
    )
    username = os.getenv("LOGIN_USERNAME", "tomsmith")
    password = os.getenv("LOGIN_PASSWORD", "SuperSecretPassword!")

    page.goto(login_url)

    login_page = LoginPage(page)
    login_page.login(username, password)

    expect(page.get_by_text("You logged into a secure area!")).to_be_visible()
