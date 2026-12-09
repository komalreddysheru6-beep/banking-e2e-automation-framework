import pytest
from playwright.sync_api import expect

from pages.transactions_page import TransactionsPage
from pages.history_page import HistoryPage

pytestmark = [pytest.mark.e2e, pytest.mark.regression]


def test_complete_banking_lifecycle(
    logged_in_page,
    banking_accounts,
    authenticated_client,
    db_client
):
    savings, current = banking_accounts

    sender = savings["account_number"]
    receiver = current["account_number"]

    transactions = TransactionsPage(logged_in_page)

    operations = [
        ("deposit", "10000", None),
        ("withdraw", "2000", None),
        ("transfer", "3000", receiver)
    ]

    references = []

    for action, amount, destination in operations:
        transactions.navigate()

        transactions.submit_transaction(
            action, sender, amount, destination
        )

        transactions.assert_success()

        reference = transactions.get_reference()
        references.append(reference)

        record = db_client.transaction(reference)

        assert record is not None
        assert record["status"] == "SUCCESS"

    sender_api = authenticated_client.balance(sender)
    receiver_api = authenticated_client.balance(receiver)

    assert sender_api.status_code == 200
    assert receiver_api.status_code == 200

    assert sender_api.json()["balance_paise"] == 500000
    assert receiver_api.json()["balance_paise"] == 300000

    assert db_client.balance(sender) == 500000
    assert db_client.balance(receiver) == 300000

    history = HistoryPage(logged_in_page)
    history.navigate()

    for reference in references:
        history.assert_reference(reference)

    expect(history.transaction_rows()).to_have_count(3)


def test_cross_customer_transfer(
    logged_in_page,
    funded_accounts,
    authenticated_client,
    second_customer,
    db_client
):
    sender = funded_accounts[0]["account_number"]
    receiver = second_customer["account"]["account_number"]

    transactions = TransactionsPage(logged_in_page)
    transactions.navigate()

    transactions.submit_transaction(
        "transfer", sender, "4000", receiver
    )

    transactions.assert_success()
    reference = transactions.get_reference()

    sender_response = authenticated_client.balance(sender)
    receiver_response = second_customer["client"].balance(receiver)

    assert sender_response.status_code == 200
    assert receiver_response.status_code == 200

    assert sender_response.json()["balance_paise"] == 600000
    assert receiver_response.json()["balance_paise"] == 400000

    assert db_client.balance(sender) == 600000
    assert db_client.balance(receiver) == 400000

    record = db_client.transaction(reference)

    assert record["amount_paise"] == 400000
    assert record["transaction_type"] == "TRANSFER"
    assert record["sender_account_id"] == db_client.account(sender)["id"]
    assert record["receiver_account_id"] == db_client.account(receiver)["id"]

    history = HistoryPage(logged_in_page)
    history.navigate()
    history.assert_reference(reference)

    receiver_history = second_customer["client"].history()

    assert receiver_history.status_code == 200

    assert reference in {
        row["reference"] for row in receiver_history.json()
    }


@pytest.mark.security
def test_cross_customer_account_isolation(
    authenticated_client, second_customer
):
    number = second_customer["account"]["account_number"]

    assert authenticated_client.account_details(number).status_code == 404
    assert authenticated_client.balance(number).status_code == 404

    response = authenticated_client.history(account_number=number)

    assert response.status_code == 404


@pytest.mark.security
def test_cross_customer_withdrawal_rejected(
    authenticated_client, second_customer, db_client
):
    number = second_customer["account"]["account_number"]

    owner = second_customer["client"]
    deposit = owner.deposit(number, 500000)

    assert deposit.status_code == 201

    response = authenticated_client.withdraw(number, 100000)

    assert response.status_code == 404
    assert db_client.balance(number) == 500000


@pytest.mark.security
def test_unauthorized_sender_transfer(
    authenticated_client,
    banking_accounts,
    second_customer,
    db_client
):
    sender = second_customer["account"]["account_number"]
    receiver = banking_accounts[0]["account_number"]

    deposit = second_customer["client"].deposit(sender, 500000)
    assert deposit.status_code == 201

    response = authenticated_client.transfer(
        sender, receiver, 100000
    )

    assert response.status_code == 404

    assert db_client.balance(sender) == 500000
    assert db_client.balance(receiver) == 0
