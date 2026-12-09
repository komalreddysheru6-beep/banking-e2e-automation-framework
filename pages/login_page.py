from config.settings import BASE_URL
from pages.base_page import BasePage
from playwright.sync_api import expect


class LoginPage(BasePage):

    def navigate(self):
        self.open("/login")

    def login(self, email, password):
        self.fill("login-email", email)
        self.fill("login-password", password)
        self.click("login-submit")

    def assert_login_success(self):
        expect(self.page).to_have_url(f"{BASE_URL}/dashboard")
        self.assert_visible("dashboard-heading")

    def assert_login_error(self):
        self.assert_visible("login-message")
