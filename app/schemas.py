from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator
)


class CustomerRegister(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr = Field(max_length=150)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("full_name", mode="before")
    @classmethod
    def clean_name(cls, value):
        return value.strip() if isinstance(value, str) else value


class CustomerLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class AccountCreate(BaseModel):
    account_type: Literal["SAVINGS", "CURRENT"] = "SAVINGS"


class AccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    account_number: str
    account_type: str
    balance_paise: int
    created_at: datetime


class MoneyRequest(BaseModel):
    amount_paise: int = Field(
        gt=0,
        le=10000000,
        strict=True
    )


class TransferRequest(MoneyRequest):
    sender_account_number: str = Field(
        min_length=10,
        max_length=20,
        pattern=r"^[0-9]+$"
    )

    receiver_account_number: str = Field(
        min_length=10,
        max_length=20,
        pattern=r"^[0-9]+$"
    )


class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reference: str
    sender_account_id: int | None
    receiver_account_id: int | None
    amount_paise: int
    transaction_type: str
    status: str
    created_at: datetime
