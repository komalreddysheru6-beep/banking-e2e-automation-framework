import secrets

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import Account


def generate_account_number(db: Session) -> str:
    for _ in range(20):
        number = str(
            1000000000 + secrets.randbelow(9000000000)
        )

        existing = db.query(Account).filter(
            Account.account_number == number
        ).first()

        if existing is None:
            return number

    raise HTTPException(
        status_code=503,
        detail="Unable to generate account number"
    )


def get_owned_account(
    db: Session,
    account_number: str,
    customer_id: int
):
    account = db.query(Account).filter(
        Account.account_number == account_number,
        Account.customer_id == customer_id
    ).first()

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    return account
