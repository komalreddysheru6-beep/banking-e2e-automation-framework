from config.settings import BASE_URL
from pages.base_page import BasePage
from playwright.sync_api import expect


class RegisterPage(BasePage):

    def navigate(self):
        self.open("/register")

    def register(self, name, email, password):
        self.fill("register-full-name", name)
        self.fill("register-email", email)
        self.fill("register-password", password)
        self.fill("register-confirm-password", password)
        self.click("register-submit")

    def assert_registration_success(self):
        expect(self.page).to_have_url(f"{BASE_URL}/login?registered=true")
