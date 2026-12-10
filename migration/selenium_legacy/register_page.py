from migration.selenium_legacy.base_page import SeleniumBasePage


class SeleniumRegisterPage(SeleniumBasePage):

    def navigate(self):
        self.open("/register")

    def register(self, name, email, password):
        self.fill("register-full-name", name)
        self.fill("register-email", email)
        self.fill("register-password", password)
        self.fill("register-confirm-password", password)
        self.click("register-submit")

    def assert_registration_success(self):
        self.assert_url("/login?registered=true")
