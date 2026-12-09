import os
import sqlite3
from pathlib import Path
from contextlib import closing

from config.settings import ROOT_DIR


class DatabaseClient:

    def __init__(self):
        self.db_path = Path(
            os.getenv(
                "BANK_TEST_DB",
                str(ROOT_DIR / "banking.db")
            )
        ).resolve()

        if not self.db_path.is_file():
            raise FileNotFoundError(self.db_path)

    def query(self, sql, parameters=()):
        uri = self.db_path.as_uri() + "?mode=ro"

        with closing(sqlite3.connect(uri, uri=True)) as conn:
            conn.row_factory = sqlite3.Row

            cursor = conn.execute(sql, parameters)

            return [dict(row) for row in cursor.fetchall()]

    def customer(self, email):
        rows = self.query(
            "SELECT * FROM customers WHERE email = ?",
            (email,)
        )
        return rows[0] if rows else None

    def account(self, number):
        rows = self.query(
            "SELECT * FROM accounts WHERE account_number = ?",
            (number,)
        )
        return rows[0] if rows else None

    def balance(self, number):
        account = self.account(number)

        if account is None:
            raise LookupError(number)

        return account["balance_paise"]

    def transaction(self, reference):
        rows = self.query(
            "SELECT * FROM transactions WHERE reference = ?",
            (reference,)
        )
        return rows[0] if rows else None

    def integrity_check(self):
        return self.query("PRAGMA integrity_check")

    def foreign_key_check(self):
        return self.query("PRAGMA foreign_key_check")
