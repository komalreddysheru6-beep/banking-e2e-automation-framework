import pytest

pytestmark = [pytest.mark.api, pytest.mark.regression]


@pytest.fixture
def transaction_data(authenticated_client, funded_accounts):
    sender = funded_accounts[0]["account_number"]
    receiver = funded_accounts[1]["account_number"]

    withdrawal = authenticated_client.withdraw(sender, 100000)
    transfer = authenticated_client.transfer(
        sender, receiver, 200000
    )

    assert withdrawal.status_code == 201
    assert transfer.status_code == 201

    return {
        "sender": sender,
        "receiver": receiver,
        "withdrawal": withdrawal.json(),
        "transfer": transfer.json()
    }


def test_transaction_history(
    authenticated_client, transaction_data
):
    response = authenticated_client.history()

    assert response.status_code == 200
    records = response.json()

    assert len(records) == 3

    references = {record["reference"] for record in records}

    assert transaction_data["transfer"]["reference"] in references
    assert transaction_data["withdrawal"]["reference"] in references


def test_history_type_filter(
    authenticated_client, transaction_data
):
    response = authenticated_client.history(
        transaction_type="TRANSFER"
    )

    assert response.status_code == 200
    records = response.json()

    assert len(records) == 1
    assert records[0]["transaction_type"] == "TRANSFER"


def test_history_account_filter(
    authenticated_client, transaction_data
):
    response = authenticated_client.history(
        account_number=transaction_data["receiver"]
    )

    assert response.status_code == 200
    records = response.json()

    assert len(records) == 1
    assert records[0]["reference"] == (
        transaction_data["transfer"]["reference"]
    )


def test_history_pagination(
    authenticated_client, transaction_data
):
    first = authenticated_client.history(limit=1, offset=0)
    second = authenticated_client.history(limit=1, offset=1)

    assert first.status_code == 200
    assert second.status_code == 200

    assert len(first.json()) == 1
    assert len(second.json()) == 1

    assert first.json()[0]["reference"] != (
        second.json()[0]["reference"]
    )


def test_history_sorting(
    authenticated_client, transaction_data
):
    response = authenticated_client.history()

    assert response.status_code == 200

    ids = [record["id"] for record in response.json()]

    assert ids == sorted(ids, reverse=True)


@pytest.mark.negative
def test_invalid_history_limit(authenticated_client):
    response = authenticated_client.history(limit=0)

    assert response.status_code == 422
