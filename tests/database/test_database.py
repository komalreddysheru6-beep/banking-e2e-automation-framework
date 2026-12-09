import pytest

pytestmark = [pytest.mark.database, pytest.mark.regression]


def test_database_integrity(db_client):
    result = db_client.integrity_check()

    assert result[0]["integrity_check"] == "ok"


def test_foreign_key_integrity(db_client):
    assert db_client.foreign_key_check() == []


def test_customer_persistence(
    db_client, registered_customer
):
    customer = db_client.customer(
        registered_customer["email"]
    )

    assert customer is not None
    assert customer["full_name"] == registered_customer["full_name"]


@pytest.mark.security
def test_password_hashing(db_client, registered_customer):
    from app.security import verify_password

    customer = db_client.customer(
        registered_customer["email"]
    )

    assert customer is not None

    password = registered_customer["password"]
    stored_hash = customer["password_hash"]

    assert stored_hash != password
    assert verify_password(password, stored_hash)


def test_account_persistence(
    db_client, banking_accounts, registered_customer
):
    customer = db_client.customer(
        registered_customer["email"]
    )

    for expected in banking_accounts:
        actual = db_client.account(
            expected["account_number"]
        )

        assert actual is not None
        assert actual["customer_id"] == customer["id"]
        assert actual["account_type"] == expected["account_type"]
        assert actual["balance_paise"] == 0


def test_deposit_database_validation(
    db_client, authenticated_client, banking_accounts
):
    number = banking_accounts[0]["account_number"]

    response = authenticated_client.deposit(number, 500000)

    assert response.status_code == 201

    transaction = db_client.transaction(
        response.json()["reference"]
    )

    account = db_client.account(number)

    assert transaction is not None
    assert transaction["amount_paise"] == 500000
    assert transaction["transaction_type"] == "DEPOSIT"
    assert transaction["receiver_account_id"] == account["id"]
    assert account["balance_paise"] == 500000


def test_withdraw_database_validation(
    db_client, authenticated_client, funded_accounts
):
    number = funded_accounts[0]["account_number"]

    response = authenticated_client.withdraw(number, 200000)

    assert response.status_code == 201

    transaction = db_client.transaction(
        response.json()["reference"]
    )

    assert transaction is not None
    assert transaction["transaction_type"] == "WITHDRAWAL"
    assert transaction["amount_paise"] == 200000
    assert transaction["sender_account_id"] == (
        db_client.account(number)["id"]
    )
    assert db_client.balance(number) == 800000


def test_transfer_database_validation(
    db_client, authenticated_client, funded_accounts
):
    sender = funded_accounts[0]["account_number"]
    receiver = funded_accounts[1]["account_number"]

    response = authenticated_client.transfer(
        sender, receiver, 300000
    )

    assert response.status_code == 201

    transaction = db_client.transaction(
        response.json()["reference"]
    )

    assert transaction is not None
    assert transaction["transaction_type"] == "TRANSFER"
    assert transaction["status"] == "SUCCESS"
    assert transaction["amount_paise"] == 300000

    sender_account = db_client.account(sender)
    receiver_account = db_client.account(receiver)

    assert transaction["sender_account_id"] == sender_account["id"]
    assert transaction["receiver_account_id"] == receiver_account["id"]

    assert sender_account["balance_paise"] == 700000
    assert receiver_account["balance_paise"] == 300000

    assert (
        sender_account["balance_paise"]
        + receiver_account["balance_paise"]
    ) == 1000000


@pytest.mark.negative
def test_failed_transfer_preserves_database(
    db_client, authenticated_client, funded_accounts
):
    sender = funded_accounts[0]["account_number"]
    receiver = funded_accounts[1]["account_number"]

    sender_id = db_client.account(sender)["id"]

    sql = """
        SELECT COUNT(*) AS total
        FROM transactions
        WHERE sender_account_id = ?
           OR receiver_account_id = ?
    """

    before = db_client.query(
        sql, (sender_id, sender_id)
    )[0]["total"]

    response = authenticated_client.transfer(
        sender, receiver, 2000000
    )

    assert response.status_code == 400

    after = db_client.query(
        sql, (sender_id, sender_id)
    )[0]["total"]

    assert db_client.balance(sender) == 1000000
    assert db_client.balance(receiver) == 0
    assert before == after


def test_unique_transaction_references(db_client):
    duplicates = db_client.query("""
        SELECT reference, COUNT(*) AS total
        FROM transactions
        GROUP BY reference
        HAVING COUNT(*) > 1
    """)

    assert duplicates == []
