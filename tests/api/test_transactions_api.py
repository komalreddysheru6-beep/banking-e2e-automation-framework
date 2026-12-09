import pytest

pytestmark = [pytest.mark.api, pytest.mark.regression]


def balance(client, number):
    response = client.balance(number)
    assert response.status_code == 200
    return response.json()["balance_paise"]


def test_deposit(authenticated_client, banking_accounts):
    number = banking_accounts[0]["account_number"]

    response = authenticated_client.deposit(number, 500000)

    assert response.status_code == 201
    assert response.json()["transaction_type"] == "DEPOSIT"
    assert response.json()["status"] == "SUCCESS"
    assert balance(authenticated_client, number) == 500000


def test_withdraw(authenticated_client, funded_accounts):
    number = funded_accounts[0]["account_number"]

    response = authenticated_client.withdraw(number, 200000)

    assert response.status_code == 201
    assert response.json()["transaction_type"] == "WITHDRAWAL"
    assert balance(authenticated_client, number) == 800000


def test_transfer(authenticated_client, funded_accounts):
    sender = funded_accounts[0]["account_number"]
    receiver = funded_accounts[1]["account_number"]

    response = authenticated_client.transfer(
        sender, receiver, 300000
    )

    assert response.status_code == 201
    assert response.json()["transaction_type"] == "TRANSFER"
    assert response.json()["status"] == "SUCCESS"

    sender_balance = balance(authenticated_client, sender)
    receiver_balance = balance(authenticated_client, receiver)

    assert sender_balance == 700000
    assert receiver_balance == 300000
    assert sender_balance + receiver_balance == 1000000


@pytest.mark.negative
def test_insufficient_withdrawal(
    authenticated_client, funded_accounts
):
    number = funded_accounts[0]["account_number"]

    response = authenticated_client.withdraw(number, 2000000)

    assert response.status_code == 400
    assert balance(authenticated_client, number) == 1000000


@pytest.mark.negative
def test_insufficient_transfer(
    authenticated_client, funded_accounts
):
    sender = funded_accounts[0]["account_number"]
    receiver = funded_accounts[1]["account_number"]

    response = authenticated_client.transfer(
        sender, receiver, 2000000
    )

    assert response.status_code == 400
    assert balance(authenticated_client, sender) == 1000000
    assert balance(authenticated_client, receiver) == 0


@pytest.mark.negative
def test_self_transfer(authenticated_client, funded_accounts):
    number = funded_accounts[0]["account_number"]

    response = authenticated_client.transfer(
        number, number, 100000
    )

    assert response.status_code == 400
    assert balance(authenticated_client, number) == 1000000


@pytest.mark.negative
@pytest.mark.parametrize("amount", [0, -100, 10000001])
def test_invalid_deposit_amount(
    authenticated_client, banking_accounts, amount
):
    number = banking_accounts[0]["account_number"]

    response = authenticated_client.deposit(number, amount)

    assert response.status_code == 422
    assert balance(authenticated_client, number) == 0


@pytest.mark.security
def test_unauthorized_deposit(banking_client, banking_accounts):
    number = banking_accounts[0]["account_number"]

    # banking_client and authenticated_client share api_session.
    # Remove the token only for this request.
    response = banking_client.request(
        "POST",
        f"/transactions/deposit/{number}",
        json={"amount_paise": 100000},
        headers={"Authorization": None}
    )

    assert response.status_code == 401
