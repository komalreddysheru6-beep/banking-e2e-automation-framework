from migration.selenium_legacy.base_page import SeleniumBasePage


class SeleniumLoginPage(SeleniumBasePage):

    def navigate(self):
        self.open("/login")

    def login(self, email, password):
        self.fill("login-email", email)
        self.fill("login-password", password)
        self.click("login-submit")

    def assert_login_success(self):
        self.assert_url("/dashboard")
        self.assert_visible("dashboard-heading")

    def assert_login_error(self):
        self.assert_visible("login-message")
