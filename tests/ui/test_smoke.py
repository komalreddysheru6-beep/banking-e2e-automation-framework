from config.settings import BASE_URL
import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage
from pages.register_page import RegisterPage
from pages.dashboard_page import DashboardPage

pytestmark = [pytest.mark.ui, pytest.mark.smoke]


def test_homepage_loads(banking_page, app_url):
    banking_page.goto(app_url)

    expect(
        banking_page.get_by_test_id("homepage-heading")
    ).to_be_visible()


def test_customer_registration(banking_page, customer_data):
    registration = RegisterPage(banking_page)
    registration.navigate()

    registration.register(
        customer_data["full_name"],
        customer_data["email"],
        customer_data["password"]
    )

    registration.assert_registration_success()


def test_customer_login(banking_page, registered_customer):
    login = LoginPage(banking_page)
    login.navigate()

    login.login(
        registered_customer["email"],
        registered_customer["password"]
    )

    login.assert_login_success()

    dashboard = DashboardPage(banking_page)
    dashboard.assert_customer(registered_customer["full_name"])


@pytest.mark.negative
def test_invalid_login(banking_page, registered_customer):
    login = LoginPage(banking_page)
    login.navigate()

    login.login(
        registered_customer["email"],
        "IncorrectPassword123"
    )

    login.assert_login_error()

    expect(banking_page).to_have_url(f"{BASE_URL}/login")


@pytest.mark.security
def test_unauthenticated_dashboard(banking_page, app_url):
    banking_page.goto(f"{app_url}/dashboard")

    expect(banking_page).to_have_url(f"{BASE_URL}/login")


def test_customer_logout(banking_page, registered_customer):
    login = LoginPage(banking_page)
    login.navigate()

    login.login(
        registered_customer["email"],
        registered_customer["password"]
    )

    login.assert_login_success()

    dashboard = DashboardPage(banking_page)
    dashboard.logout()

    assert banking_page.evaluate(
        "sessionStorage.getItem('rdr2_access_token')"
    ) is None
