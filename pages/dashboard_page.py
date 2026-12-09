from config.settings import BASE_URL
from pages.base_page import BasePage
from playwright.sync_api import expect


class DashboardPage(BasePage):

    def navigate(self):
        self.open("/dashboard")

    def assert_customer(self, name):
        expect(self.page.locator("#customer-name")).to_have_text(name)

    def assert_balance(self, expected):
        expect(self.locator("total-balance")).to_have_text(expected)

    def logout(self):
        self.click("logout-button")
        expect(self.page).to_have_url(f"{BASE_URL}/login?logout=true")
