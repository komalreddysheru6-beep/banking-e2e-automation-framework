import json
import pytest

from config.settings import ROOT_DIR

pytestmark = [pytest.mark.api, pytest.mark.regression]

DATA_FILE = ROOT_DIR / "test_data" / "deposit_cases.json"

with DATA_FILE.open(encoding="utf-8") as file:
    TEST_CASES = json.load(file)


@pytest.mark.parametrize(
    "case",
    TEST_CASES,
    ids=[case["id"] for case in TEST_CASES]
)
def test_deposit_data_driven(
    authenticated_client,
    banking_accounts,
    db_client,
    case
):
    number = banking_accounts[0]["account_number"]

    response = authenticated_client.deposit(
        number,
        case["amount"]
    )

    assert response.status_code == case["expected_status"], response.text

    balance = authenticated_client.balance(number)

    assert balance.status_code == 200
    assert balance.json()["balance_paise"] == case["expected_balance"]

    assert db_client.balance(number) == case["expected_balance"]
