from pages.base_page import BasePage
from playwright.sync_api import expect


class TransactionsPage(BasePage):

    def navigate(self):
        self.open("/transactions")

    def submit_transaction(
        self, action, account_number, amount, receiver=None
    ):
        self.select("transaction-action", action)
        self.select("source-account", account_number)

        if receiver is not None:
            self.fill("receiver-account", receiver)

        self.fill("transaction-amount", amount)
        self.click("transaction-submit")

    def assert_success(self):
        self.assert_visible("transaction-receipt")
        expect(self.locator("receipt-status")).to_have_text("SUCCESS")

    def get_reference(self):
        return self.locator("receipt-reference").inner_text()

    def assert_error(self):
        expect(self.locator("transaction-message")).to_be_visible()
