import pytest

pytestmark = [pytest.mark.api, pytest.mark.regression]


def test_register_customer(banking_client, customer_data):
    response = banking_client.register(customer_data)

    assert response.status_code == 201
    body = response.json()

    assert body["email"] == customer_data["email"]
    assert body["full_name"] == customer_data["full_name"]
    assert "password" not in body
    assert "password_hash" not in body


@pytest.mark.negative
def test_duplicate_registration(
    banking_client, registered_customer
):
    response = banking_client.register(registered_customer)

    assert response.status_code == 409


def test_valid_login(banking_client, registered_customer):
    response = banking_client.login(
        registered_customer["email"],
        registered_customer["password"]
    )

    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["token_type"].lower() == "bearer"


@pytest.mark.negative
def test_invalid_password(
    banking_client, registered_customer
):
    response = banking_client.login(
        registered_customer["email"],
        "WrongPassword@123"
    )

    assert response.status_code == 401


def test_customer_profile(
    authenticated_client, registered_customer
):
    response = authenticated_client.profile()

    assert response.status_code == 200
    assert response.json()["email"] == registered_customer["email"]
    assert "password_hash" not in response.json()


@pytest.mark.security
def test_profile_without_token(banking_client):
    response = banking_client.profile()

    assert response.status_code == 401


@pytest.mark.security
def test_profile_invalid_token(banking_client):
    banking_client.authenticate("invalid-token")

    response = banking_client.profile()

    assert response.status_code == 401


@pytest.mark.security
def test_logout_revokes_token(
    banking_client, registered_customer
):
    login = banking_client.login(
        registered_customer["email"],
        registered_customer["password"]
    )

    assert login.status_code == 200

    banking_client.authenticate(
        login.json()["access_token"]
    )

    assert banking_client.profile().status_code == 200
    assert banking_client.logout().status_code == 200
    assert banking_client.profile().status_code == 401
