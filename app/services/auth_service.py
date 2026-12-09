from datetime import datetime, timedelta, timezone
from threading import Lock

from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Customer
from app.security import generate_access_token


TOKEN_EXPIRY_MINUTES = 60

active_tokens = {}
token_lock = Lock()

bearer_scheme = HTTPBearer(auto_error=False)


def create_session(customer_id: int) -> str:
    token = generate_access_token()

    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=TOKEN_EXPIRY_MINUTES
    )

    with token_lock:
        active_tokens[token] = {
            "customer_id": customer_id,
            "expires_at": expires_at
        }

    return token


def revoke_session(token: str):
    with token_lock:
        active_tokens.pop(token, None)


def get_current_customer(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: Session = Depends(get_db)
):
    unauthorized = HTTPException(
        status_code=401,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise unauthorized

    token = credentials.credentials

    with token_lock:
        session = active_tokens.get(token)

        if session is None:
            raise unauthorized

        if session["expires_at"] <= datetime.now(timezone.utc):
            active_tokens.pop(token, None)
            raise unauthorized

        customer_id = session["customer_id"]

    customer = db.get(Customer, customer_id)

    if customer is None:
        raise unauthorized

    return customer
