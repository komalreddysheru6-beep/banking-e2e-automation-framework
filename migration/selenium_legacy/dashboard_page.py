from migration.selenium_legacy.base_page import SeleniumBasePage
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


class SeleniumDashboardPage(SeleniumBasePage):

    def navigate(self):
        self.open("/dashboard")
        self.assert_visible("dashboard-heading")

    def assert_customer(self, customer_name):
        self.wait.until(
            EC.text_to_be_present_in_element(
                (By.ID, "customer-name"),
                customer_name
            )
        )

    def logout(self):
        self.click("logout-button")
        self.assert_url("/login?logout=true")
