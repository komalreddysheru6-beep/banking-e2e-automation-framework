from migration.selenium_legacy.base_page import SeleniumBasePage
from migration.selenium_legacy.login_page import SeleniumLoginPage
from migration.selenium_legacy.register_page import SeleniumRegisterPage
from migration.selenium_legacy.accounts_page import SeleniumAccountsPage
from migration.selenium_legacy.transactions_page import SeleniumTransactionsPage
from migration.selenium_legacy.dashboard_page import SeleniumDashboardPage


def get_balance(session, url, account_number):
    response = session.get(
        f"{url}/api/accounts/{account_number}/balance",
        timeout=15
    )
    assert response.status_code == 200
    return response.json()["balance_paise"]


def test_homepage(driver, application_url):
    page = SeleniumBasePage(driver, application_url)
    page.open("/")
    page.assert_visible("homepage-heading")
    page.assert_visible("open-account-button")
    page.assert_visible("sign-in-button")


def test_registration(driver, application_url, customer_data):
    page = SeleniumRegisterPage(driver, application_url)
    page.navigate()

    page.register(
        customer_data["full_name"],
        customer_data["email"],
        customer_data["password"]
    )

    page.assert_registration_success()


def test_valid_login(driver, application_url, registered_customer):
    page = SeleniumLoginPage(driver, application_url)
    page.navigate()

    page.login(
        registered_customer["email"],
        registered_customer["password"]
    )

    page.assert_login_success()

    dashboard = SeleniumDashboardPage(driver, application_url)
    dashboard.assert_customer(registered_customer["full_name"])


def test_invalid_login(driver, application_url, registered_customer):
    page = SeleniumLoginPage(driver, application_url)
    page.navigate()
    page.login(
        registered_customer["email"],
        "IncorrectPassword@2026"
    )
    page.assert_login_error()
    page.assert_url("/login")


def test_account_creation(logged_in_driver, application_url):
    page = SeleniumAccountsPage(
        logged_in_driver,
        application_url
    )
    page.navigate()
    page.create_account("SAVINGS")
    page.assert_account_created("SAVINGS")
    assert len(page.account_numbers()) == 1


def test_fund_deposit(
    logged_in_driver, application_url, accounts, api_session
):
    account_number = accounts[0]["account_number"]

    page = SeleniumTransactionsPage(
        logged_in_driver,
        application_url
    )

    page.navigate()
    page.submit_transaction("deposit", account_number, 5000)
    page.assert_success()
    assert page.get_reference()

    assert get_balance(
        api_session, application_url, account_number
    ) == 500000


def test_fund_transfer(
    logged_in_driver, application_url, accounts, api_session
):
    sender = accounts[0]["account_number"]
    receiver = accounts[1]["account_number"]

    response = api_session.post(
        f"{application_url}/api/transactions/deposit/{sender}",
        json={"amount_paise": 1000000},
        timeout=15
    )

    assert response.status_code == 201

    page = SeleniumTransactionsPage(
        logged_in_driver,
        application_url
    )

    page.navigate()
    page.submit_transaction(
        "transfer", sender, 3000, receiver
    )
    page.assert_success()
    assert page.get_reference()

    assert get_balance(
        api_session, application_url, sender
    ) == 700000

    assert get_balance(
        api_session, application_url, receiver
    ) == 300000


def test_logout(logged_in_driver, application_url):
    page = SeleniumDashboardPage(
        logged_in_driver,
        application_url
    )
    page.logout()
    page.assert_visible("login-heading")
