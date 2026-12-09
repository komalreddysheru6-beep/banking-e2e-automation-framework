from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import Account, Transaction
from app.services.account_service import get_owned_account


def get_transaction_history(
    db: Session,
    customer_id: int,
    account_number: str | None = None,
    transaction_type: str | None = None,
    limit: int = 20,
    offset: int = 0
):
    if account_number:
        account = get_owned_account(
            db,
            account_number,
            customer_id
        )

        query = db.query(Transaction).filter(
            or_(
                Transaction.sender_account_id == account.id,
                Transaction.receiver_account_id == account.id
            )
        )

    else:
        account_ids = select(Account.id).where(
            Account.customer_id == customer_id
        )

        query = db.query(Transaction).filter(
            or_(
                Transaction.sender_account_id.in_(account_ids),
                Transaction.receiver_account_id.in_(account_ids)
            )
        )

    if transaction_type:
        query = query.filter(
            Transaction.transaction_type == transaction_type
        )

    return (
        query.order_by(
            Transaction.created_at.desc(),
            Transaction.id.desc()
        )
        .offset(offset)
        .limit(limit)
        .all()
    )
