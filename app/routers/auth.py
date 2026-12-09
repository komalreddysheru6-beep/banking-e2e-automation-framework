from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import Customer

from app.schemas import (
    CustomerRegister,
    CustomerLogin,
    CustomerResponse,
    TokenResponse
)

from app.security import (
    hash_password,
    verify_password
)

from app.services.auth_service import (
    create_session,
    revoke_session,
    get_current_customer,
    bearer_scheme
)


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=CustomerResponse,
    status_code=201
)
def register(
    data: CustomerRegister,
    db: Session = Depends(get_db)
):
    email = str(data.email).lower()

    existing_customer = db.query(Customer).filter(
        Customer.email == email
    ).first()

    if existing_customer:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    customer = Customer(
        full_name=data.full_name,
        email=email,
        password_hash=hash_password(data.password)
    )

    db.add(customer)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    db.refresh(customer)

    return customer


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    data: CustomerLogin,
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.email == str(data.email).lower()
    ).first()

    if customer is None or not verify_password(
        data.password,
        customer.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_session(customer.id)

    return TokenResponse(access_token=token)


@router.get(
    "/me",
    response_model=CustomerResponse
)
def get_profile(
    customer: Customer = Depends(get_current_customer)
):
    return customer


@router.post("/logout")
def logout(
    credentials=Depends(bearer_scheme),
    customer: Customer = Depends(get_current_customer)
):
    revoke_session(credentials.credentials)

    return {"message": "Logged out successfully"}
