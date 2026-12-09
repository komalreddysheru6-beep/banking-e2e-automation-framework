from pages.base_page import BasePage


class AccountsPage(BasePage):

    def navigate(self):
        self.open("/accounts")

    def create_account(self, account_type):
        self.select("account-type", account_type)
        self.click("create-account-submit")

    def account_cards(self):
        return self.locator("bank-account-card")

    def account_numbers(self):
        return self.locator("bank-account-number").all_text_contents()
