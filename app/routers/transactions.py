from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Customer

from app.schemas import (
    MoneyRequest,
    TransferRequest,
    TransactionResponse
)

from app.services.auth_service import get_current_customer

from app.services.transaction_service import (
    deposit,
    withdraw,
    transfer
)


router = APIRouter(
    prefix="/api/transactions",
    tags=["Transactions"]
)


@router.post(
    "/deposit/{account_number}",
    response_model=TransactionResponse,
    status_code=201
)
def deposit_money(
    account_number: str,
    data: MoneyRequest,
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    return deposit(
        db,
        customer.id,
        account_number,
        data.amount_paise
    )


@router.post(
    "/withdraw/{account_number}",
    response_model=TransactionResponse,
    status_code=201
)
def withdraw_money(
    account_number: str,
    data: MoneyRequest,
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    return withdraw(
        db,
        customer.id,
        account_number,
        data.amount_paise
    )


@router.post(
    "/transfer",
    response_model=TransactionResponse,
    status_code=201
)
def transfer_money(
    data: TransferRequest,
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    return transfer(
        db,
        customer.id,
        data.sender_account_number,
        data.receiver_account_number,
        data.amount_paise
    )


from typing import Literal
from fastapi import Query

from app.services.history_service import get_transaction_history


@router.get(
    "/history",
    response_model=list[TransactionResponse]
)
def transaction_history(
    account_number: str | None = None,
    transaction_type: Literal[
        "DEPOSIT", "WITHDRAWAL", "TRANSFER"
    ] | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):
    return get_transaction_history(
        db=db,
        customer_id=customer.id,
        account_number=account_number,
        transaction_type=transaction_type,
        limit=limit,
        offset=offset
    )
