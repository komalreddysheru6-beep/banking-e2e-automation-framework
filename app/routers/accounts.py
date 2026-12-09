from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import Account, Customer
from app.schemas import AccountCreate, AccountResponse

from app.services.auth_service import get_current_customer

from app.services.account_service import (
    generate_account_number,
    get_owned_account
)


router = APIRouter(
    prefix="/api/accounts",
    tags=["Accounts"]
)


@router.post(
    "",
    response_model=AccountResponse,
    status_code=201
)
def create_account(
    data: AccountCreate,
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    account = Account(
        customer_id=customer.id,
        account_number=generate_account_number(db),
        account_type=data.account_type,
        balance_paise=0
    )

    db.add(account)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Account creation conflict"
        )

    db.refresh(account)

    return account


@router.get(
    "",
    response_model=list[AccountResponse]
)
def list_accounts(
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    return db.query(Account).filter(
        Account.customer_id == customer.id
    ).order_by(Account.id).all()


@router.get(
    "/{account_number}",
    response_model=AccountResponse
)
def get_account(
    account_number: str,
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    return get_owned_account(
        db,
        account_number,
        customer.id
    )


@router.get("/{account_number}/balance")
def get_balance(
    account_number: str,
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    account = get_owned_account(
        db,
        account_number,
        customer.id
    )

    return {
        "account_number": account.account_number,
        "balance_paise": account.balance_paise,
        "currency": "INR"
    }
