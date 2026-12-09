import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.database import Base
from app.models import Customer, Account, Transaction
from app.services import transaction_service

pytestmark = [
    pytest.mark.database,
    pytest.mark.regression
]


def test_transfer_rollback_after_debit(monkeypatch):
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    try:
        with Session(engine) as db:
            customer = Customer(
                full_name="Rollback Test Customer",
                email="rollback@example.com",
                password_hash="test-only"
            )

            db.add(customer)
            db.flush()

            customer_id = customer.id

            sender = Account(
                customer_id=customer_id,
                account_number="1000000001",
                account_type="SAVINGS",
                balance_paise=1000000
            )

            receiver = Account(
                customer_id=customer_id,
                account_number="1000000002",
                account_type="CURRENT",
                balance_paise=0
            )

            db.add_all([sender, receiver])
            db.commit()

            sender_id = sender.id
            receiver_id = receiver.id

            def simulate_credit_failure(*args, **kwargs):
                debited_balance = db.execute(
                    select(Account.balance_paise).where(
                        Account.id == sender_id
                    )
                ).scalar_one()

                assert debited_balance == 700000

                raise RuntimeError("Simulated credit failure")

            monkeypatch.setattr(
                transaction_service,
                "credit_account",
                simulate_credit_failure
            )

            with pytest.raises(
                RuntimeError,
                match="Simulated credit failure"
            ):
                transaction_service.transfer(
                    db,
                    customer_id,
                    "1000000001",
                    "1000000002",
                    300000
                )

            db.expire_all()

            assert db.get(
                Account, sender_id
            ).balance_paise == 1000000

            assert db.get(
                Account, receiver_id
            ).balance_paise == 0

            transactions = db.execute(
                select(Transaction)
            ).scalars().all()

            assert transactions == []

    finally:
        engine.dispose()
