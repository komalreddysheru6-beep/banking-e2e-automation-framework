from migration.selenium_legacy.base_page import SeleniumBasePage
from selenium.webdriver.support import expected_conditions as EC


class SeleniumAccountsPage(SeleniumBasePage):

    def navigate(self):
        self.open("/accounts")
        self.assert_visible("accounts-heading")

    def create_account(self, account_type):
        self.select("account-type", account_type)
        self.click("create-account-submit")

    def account_numbers(self, expected_count=1):
        locator = self.locator("bank-account-number")

        self.wait.until(
            lambda driver: len(
                driver.find_elements(*locator)
            ) >= expected_count
        )

        return [
            element.text
            for element in self.driver.find_elements(*locator)
        ]

    def assert_account_created(self, account_type):
        self.wait.until(
            lambda driver: any(
                account_type.lower() in card.text.lower()
                for card in driver.find_elements(
                    *self.locator("bank-account-card")
                )
            )
        )
