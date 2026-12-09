import pytest

from pytest_bdd import scenarios, given, when, then, parsers

pytestmark = [pytest.mark.bdd, pytest.mark.regression]

scenarios("../../features/banking.feature")


@given(
    "a customer with funded bank accounts",
    target_fixture="banking_context"
)
def prepare_accounts(funded_accounts, authenticated_client):
    savings, current = funded_accounts

    return {
        "client": authenticated_client,
        "savings": savings["account_number"],
        "current": current["account_number"],
        "response": None
    }


@when(parsers.parse("the customer deposits {amount:d} rupees"))
def deposit(banking_context, amount):
    banking_context["response"] = banking_context["client"].deposit(
        banking_context["savings"],
        amount * 100
    )


@when(parsers.parse("the customer withdraws {amount:d} rupees"))
def withdraw(banking_context, amount):
    banking_context["response"] = banking_context["client"].withdraw(
        banking_context["savings"],
        amount * 100
    )


@when(parsers.parse("the customer transfers {amount:d} rupees"))
def transfer(banking_context, amount):
    banking_context["response"] = banking_context["client"].transfer(
        banking_context["savings"],
        banking_context["current"],
        amount * 100
    )


@then("the transaction should succeed")
def verify_success(banking_context):
    response = banking_context["response"]

    assert response.status_code == 201
    assert response.json()["status"] == "SUCCESS"


@then("the transaction should be rejected")
def verify_rejection(banking_context):
    assert banking_context["response"].status_code == 400


@then(parsers.parse("the savings balance should be {amount:d} rupees"))
def verify_savings_balance(banking_context, amount):
    response = banking_context["client"].balance(
        banking_context["savings"]
    )

    assert response.status_code == 200
    assert response.json()["balance_paise"] == amount * 100


@then(parsers.parse("the current balance should be {amount:d} rupees"))
def verify_current_balance(banking_context, amount):
    response = banking_context["client"].balance(
        banking_context["current"]
    )

    assert response.status_code == 200
    assert response.json()["balance_paise"] == amount * 100
