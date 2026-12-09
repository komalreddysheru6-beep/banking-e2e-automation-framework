import pytest

pytestmark = [pytest.mark.api, pytest.mark.regression]


@pytest.mark.parametrize("account_type", ["SAVINGS", "CURRENT"])
def test_create_account(authenticated_client, account_type):
    response = authenticated_client.create_account(account_type)

    assert response.status_code == 201
    body = response.json()

    assert body["account_type"] == account_type
    assert body["balance_paise"] == 0
    assert body["account_number"].isdigit()


def test_list_accounts(authenticated_client, banking_accounts):
    response = authenticated_client.list_accounts()

    assert response.status_code == 200
    assert len(response.json()) == 2

    expected = {a["account_number"] for a in banking_accounts}
    actual = {a["account_number"] for a in response.json()}

    assert actual == expected


def test_account_details(authenticated_client, banking_accounts):
    account = banking_accounts[0]
    response = authenticated_client.account_details(
        account["account_number"]
    )

    assert response.status_code == 200
    assert response.json()["account_number"] == account["account_number"]
    assert response.json()["account_type"] == account["account_type"]


@pytest.mark.negative
def test_invalid_account_type(authenticated_client):
    response = authenticated_client.create_account("INVALID")

    assert response.status_code == 422


@pytest.mark.security
def test_accounts_without_token(banking_client):
    assert banking_client.list_accounts().status_code == 401
