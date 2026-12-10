from migration.selenium_legacy.base_page import SeleniumBasePage
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select


class SeleniumTransactionsPage(SeleniumBasePage):

    def navigate(self):
        self.open("/transactions")
        self.assert_visible("transactions-heading")

    def submit_transaction(
        self, action, account_number, amount, receiver=None
    ):
        self.select("transaction-action", action)

        self.wait.until(
            lambda driver: account_number in [
                option.get_attribute("value")
                for option in Select(
                    driver.find_element(
                        *self.locator("source-account")
                    )
                ).options
            ]
        )

        self.select("source-account", account_number)

        if receiver is not None:
            self.fill("receiver-account", receiver)

        self.fill("transaction-amount", amount)
        self.click("transaction-submit")

    def assert_success(self):
        self.assert_visible("transaction-receipt")

        self.wait.until(
            EC.text_to_be_present_in_element(
                self.locator("receipt-status"),
                "SUCCESS"
            )
        )

    def get_reference(self):
        return self.get_text("receipt-reference")

    def assert_error(self):
        self.assert_visible("transaction-message")
