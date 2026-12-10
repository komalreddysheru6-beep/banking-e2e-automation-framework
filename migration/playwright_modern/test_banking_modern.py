from playwright.sync_api import expect

from pages.login_page import LoginPage
from pages.register_page import RegisterPage
from pages.accounts_page import AccountsPage
from pages.transactions_page import TransactionsPage
from pages.dashboard_page import DashboardPage

from migration.selenium_legacy.test_banking_legacy import (
    get_balance,
)


def test_homepage(page, application_url):
    page.goto(application_url)

    for test_id in [
        "homepage-heading",
        "open-account-button",
        "sign-in-button"
    ]:
        expect(page.get_by_test_id(test_id)).to_be_visible()


def test_registration(page, application_url, customer_data):
    register = RegisterPage(page)
    register.navigate()

    register.register(
        customer_data["full_name"],
        customer_data["email"],
        customer_data["password"]
    )

    register.assert_registration_success()


def test_valid_login(page, application_url, registered_customer):
    login = LoginPage(page)
    login.navigate()

    login.login(
        registered_customer["email"],
        registered_customer["password"]
    )

    login.assert_login_success()

    dashboard = DashboardPage(page)
    dashboard.assert_customer(
        registered_customer["full_name"]
    )


def test_invalid_login(page, application_url, registered_customer):
    login = LoginPage(page)
    login.navigate()

    login.login(
        registered_customer["email"],
        "IncorrectPassword@2026"
    )

    login.assert_login_error()

    expect(page).to_have_url(
        f"{application_url}/login"
    )


def test_account_creation(logged_in_page, application_url):
    accounts_page = AccountsPage(logged_in_page)
    accounts_page.navigate()
    accounts_page.create_account("SAVINGS")

    cards = logged_in_page.get_by_test_id(
        "bank-account-card"
    )

    expect(cards).to_have_count(1)
    expect(cards.first).to_contain_text("SAVINGS", ignore_case=True)

    expect(
        logged_in_page.get_by_test_id("bank-account-number")
    ).to_have_count(1)


def test_fund_deposit(
    logged_in_page, application_url, accounts, api_session
):
    account_number = accounts[0]["account_number"]

    transactions = TransactionsPage(logged_in_page)
    transactions.navigate()

    transactions.submit_transaction(
        "deposit", account_number, 5000
    )

    transactions.assert_success()
    assert transactions.get_reference()

    assert get_balance(
        api_session, application_url, account_number
    ) == 500000


def test_fund_transfer(
    logged_in_page, application_url, accounts, api_session
):
    sender = accounts[0]["account_number"]
    receiver = accounts[1]["account_number"]

    response = api_session.post(
        f"{application_url}/api/transactions/deposit/{sender}",
        json={"amount_paise": 1000000},
        timeout=15
    )

    assert response.status_code == 201

    transactions = TransactionsPage(logged_in_page)
    transactions.navigate()

    transactions.submit_transaction(
        "transfer", sender, 3000, receiver
    )

    transactions.assert_success()
    assert transactions.get_reference()

    assert get_balance(
        api_session, application_url, sender
    ) == 700000

    assert get_balance(
        api_session, application_url, receiver
    ) == 300000


def test_logout(logged_in_page, application_url):
    dashboard = DashboardPage(logged_in_page)
    dashboard.logout()

    expect(
        logged_in_page.get_by_test_id("login-heading")
    ).to_be_visible()
