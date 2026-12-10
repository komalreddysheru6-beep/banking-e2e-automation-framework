import pytest

from pages.login_page import LoginPage

from migration.selenium_legacy.conftest import (
    application_url,
    customer_data,
    registered_customer,
    api_session,
    accounts,
)


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    return {
        **browser_type_launch_args,
        "channel": "chrome",
        "headless": True
    }


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "viewport": {
            "width": 1440,
            "height": 900
        }
    }


@pytest.fixture
def logged_in_page(page, registered_customer):
    login = LoginPage(page)
    login.navigate()

    login.login(
        registered_customer["email"],
        registered_customer["password"]
    )

    login.assert_login_success()
    return page
