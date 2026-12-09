from pages.base_page import BasePage
from playwright.sync_api import expect


class HistoryPage(BasePage):

    def navigate(self):
        self.open("/history")

    def filter_transactions(self, transaction_type):
        self.select("history-type", transaction_type)
        self.click("history-filter-submit")

    def filter_account(self, account_number):
        self.select("history-account", account_number)
        self.click("history-filter-submit")

    def assert_reference(self, reference):
        expect(
            self.locator("history-row").filter(has_text=reference)
        ).to_be_visible()

    def transaction_rows(self):
        return self.locator("history-row")
