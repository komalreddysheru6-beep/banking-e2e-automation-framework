from playwright.sync_api import expect
from config.settings import BASE_URL


class BasePage:

    def __init__(self, page):
        self.page = page

    def open(self, path):
        self.page.goto(f"{BASE_URL}{path}")

    def locator(self, test_id):
        return self.page.get_by_test_id(test_id)

    def click(self, test_id):
        self.locator(test_id).click()

    def fill(self, test_id, value):
        self.locator(test_id).fill(str(value))

    def select(self, test_id, value):
        self.locator(test_id).select_option(value)

    def assert_visible(self, test_id):
        expect(self.locator(test_id)).to_be_visible()
