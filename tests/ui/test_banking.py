import pytest
from playwright.sync_api import expect

from config.settings import API_URL, API_TIMEOUT
from pages.accounts_page import AccountsPage
from pages.transactions_page import TransactionsPage
from pages.history_page import HistoryPage

pytestmark = [pytest.mark.ui, pytest.mark.regression]


def get_balance(api, account_number):
    response = api.get(
        f"{API_URL}/accounts/{account_number}/balance",
        timeout=API_TIMEOUT
    )
    assert response.status_code == 200, response.text
    return response.json()["balance_paise"]


def test_create_savings_account(logged_in_page):
    accounts = AccountsPage(logged_in_page)
    accounts.navigate()
    accounts.create_account("SAVINGS")

    expect(accounts.account_cards()).to_have_count(1)
    expect(accounts.account_cards().first).to_contain_text(
        "SAVINGS", ignore_case=True
    )


def test_create_current_account(logged_in_page):
    accounts = AccountsPage(logged_in_page)
    accounts.navigate()
    accounts.create_account("CURRENT")

    expect(accounts.account_cards()).to_have_count(1)
    expect(accounts.account_cards().first).to_contain_text(
        "CURRENT", ignore_case=True
    )


def test_deposit_funds(
    logged_in_page, banking_accounts, authenticated_api
):
    savings, current = banking_accounts
    number = savings["account_number"]

    transactions = TransactionsPage(logged_in_page)
    transactions.navigate()

    transactions.submit_transaction(
        "deposit", number, "5000"
    )

    transactions.assert_success()

    assert get_balance(authenticated_api, number) == 500000


def test_withdraw_funds(
    logged_in_page, funded_accounts, authenticated_api
):
    savings, current = funded_accounts
    number = savings["account_number"]

    transactions = TransactionsPage(logged_in_page)
    transactions.navigate()

    transactions.submit_transaction(
        "withdraw", number, "2000"
    )

    transactions.assert_success()

    assert get_balance(authenticated_api, number) == 800000


def test_transfer_funds(
    logged_in_page, funded_accounts, authenticated_api
):
    savings, current = funded_accounts

    sender = savings["account_number"]
    receiver = current["account_number"]

    transactions = TransactionsPage(logged_in_page)
    transactions.navigate()

    transactions.submit_transaction(
        "transfer", sender, "3000", receiver
    )

    transactions.assert_success()

    assert get_balance(authenticated_api, sender) == 700000
    assert get_balance(authenticated_api, receiver) == 300000


@pytest.mark.negative
def test_insufficient_balance(
    logged_in_page, funded_accounts, authenticated_api
):
    savings, current = funded_accounts
    number = savings["account_number"]

    transactions = TransactionsPage(logged_in_page)
    transactions.navigate()

    transactions.submit_transaction(
        "withdraw", number, "15000"
    )

    transactions.assert_error()

    expect(
        transactions.locator("transaction-message")
    ).to_contain_text("insufficient", ignore_case=True)

    assert get_balance(authenticated_api, number) == 1000000


@pytest.mark.negative
def test_self_transfer(
    logged_in_page, funded_accounts, authenticated_api
):
    savings, current = funded_accounts
    number = savings["account_number"]

    transactions = TransactionsPage(logged_in_page)
    transactions.navigate()

    transactions.submit_transaction(
        "transfer", number, "1000", number
    )

    transactions.assert_error()

    expect(
        transactions.locator("transaction-receipt")
    ).to_be_hidden()

    assert get_balance(authenticated_api, number) == 1000000


def test_transaction_history(
    logged_in_page, banking_accounts
):
    savings, current = banking_accounts

    transactions = TransactionsPage(logged_in_page)
    transactions.navigate()

    transactions.submit_transaction(
        "deposit", savings["account_number"], "2500"
    )

    transactions.assert_success()
    reference = transactions.get_reference()

    history = HistoryPage(logged_in_page)
    history.navigate()

    history.assert_reference(reference)
    history.filter_transactions("DEPOSIT")
    history.assert_reference(reference)

    expect(history.transaction_rows()).to_have_count(1)
