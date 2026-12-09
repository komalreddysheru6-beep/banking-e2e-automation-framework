import requests

from config.settings import API_URL, API_TIMEOUT


class BankingClient:

    def __init__(self, session=None):
        self.session = (
            session if session is not None
            else requests.Session()
        )

    def request(self, method, endpoint, **kwargs):
        kwargs.setdefault("timeout", API_TIMEOUT)

        return self.session.request(
            method,
            f"{API_URL}{endpoint}",
            **kwargs
        )

    def register(self, customer):
        return self.request(
            "POST", "/auth/register", json=customer
        )

    def login(self, email, password):
        return self.request(
            "POST",
            "/auth/login",
            json={"email": email, "password": password}
        )

    def authenticate(self, token):
        self.session.headers.update({
            "Authorization": f"Bearer {token}"
        })

    def profile(self):
        return self.request("GET", "/auth/me")

    def logout(self):
        return self.request("POST", "/auth/logout")

    def create_account(self, account_type):
        return self.request(
            "POST",
            "/accounts",
            json={"account_type": account_type}
        )

    def list_accounts(self):
        return self.request("GET", "/accounts")

    def account_details(self, number):
        return self.request(
            "GET", f"/accounts/{number}"
        )

    def balance(self, number):
        return self.request(
            "GET", f"/accounts/{number}/balance"
        )

    def deposit(self, number, amount):
        return self.request(
            "POST",
            f"/transactions/deposit/{number}",
            json={"amount_paise": amount}
        )

    def withdraw(self, number, amount):
        return self.request(
            "POST",
            f"/transactions/withdraw/{number}",
            json={"amount_paise": amount}
        )

    def transfer(self, sender, receiver, amount):
        return self.request(
            "POST",
            "/transactions/transfer",
            json={
                "sender_account_number": sender,
                "receiver_account_number": receiver,
                "amount_paise": amount
            }
        )

    def history(self, **params):
        return self.request(
            "GET",
            "/transactions/history",
            params=params
        )

    def close(self):
        self.session.close()
