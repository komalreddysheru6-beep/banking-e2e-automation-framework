from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.models import Account, Transaction
from app.services.account_service import get_owned_account


def generate_reference():
    return f"TXN-{uuid4().hex.upper()}"


def validate_amount(amount_paise):
    if type(amount_paise) is not int:
        raise HTTPException(422, "Amount must be an integer")

    if not 1 <= amount_paise <= 10000000:
        raise HTTPException(422, "Invalid transaction amount")


def debit_account(db, account_id, amount_paise):
    result = db.execute(
        update(Account)
        .where(
            Account.id == account_id,
            Account.balance_paise >= amount_paise
        )
        .values(
            balance_paise=Account.balance_paise - amount_paise
        )
    )

    if result.rowcount != 1:
        raise HTTPException(
            status_code=400,
            detail="Insufficient funds"
        )


def credit_account(db, account_id, amount_paise):
    result = db.execute(
        update(Account)
        .where(Account.id == account_id)
        .values(
            balance_paise=Account.balance_paise + amount_paise
        )
    )

    if result.rowcount != 1:
        raise HTTPException(404, "Account not found")


def deposit(
    db: Session,
    customer_id: int,
    account_number: str,
    amount_paise: int
):
    validate_amount(amount_paise)

    try:
        account = get_owned_account(
            db, account_number, customer_id
        )

        credit_account(db, account.id, amount_paise)

        transaction = Transaction(
            reference=generate_reference(),
            receiver_account_id=account.id,
            amount_paise=amount_paise,
            transaction_type="DEPOSIT",
            status="SUCCESS"
        )

        db.add(transaction)
        db.commit()

        return transaction

    except Exception:
        db.rollback()
        raise


def withdraw(
    db: Session,
    customer_id: int,
    account_number: str,
    amount_paise: int
):
    validate_amount(amount_paise)

    try:
        account = get_owned_account(
            db, account_number, customer_id
        )

        debit_account(db, account.id, amount_paise)

        transaction = Transaction(
            reference=generate_reference(),
            sender_account_id=account.id,
            amount_paise=amount_paise,
            transaction_type="WITHDRAWAL",
            status="SUCCESS"
        )

        db.add(transaction)
        db.commit()

        return transaction

    except Exception:
        db.rollback()
        raise


def transfer(
    db: Session,
    customer_id: int,
    sender_account_number: str,
    receiver_account_number: str,
    amount_paise: int
):
    validate_amount(amount_paise)

    try:
        sender = get_owned_account(
            db,
            sender_account_number,
            customer_id
        )

        if sender_account_number == receiver_account_number:
            raise HTTPException(
                status_code=400,
                detail="Cannot transfer to the same account"
            )

        receiver = db.query(Account).filter(
            Account.account_number == receiver_account_number
        ).first()

        if receiver is None:
            raise HTTPException(
                status_code=404,
                detail="Receiver account not found"
            )

        debit_account(db, sender.id, amount_paise)
        credit_account(db, receiver.id, amount_paise)

        transaction = Transaction(
            reference=generate_reference(),
            sender_account_id=sender.id,
            receiver_account_id=receiver.id,
            amount_paise=amount_paise,
            transaction_type="TRANSFER",
            status="SUCCESS"
        )

        db.add(transaction)
        db.commit()

        return transaction

    except Exception:
        db.rollback()
        raise
