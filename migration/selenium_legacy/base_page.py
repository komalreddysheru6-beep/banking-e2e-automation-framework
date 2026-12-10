from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    ElementClickInterceptedException,
    StaleElementReferenceException
)


class SeleniumBasePage:

    def __init__(self, driver, base_url, timeout=15):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, timeout)

    def locator(self, test_id):
        return By.CSS_SELECTOR, f'[data-testid="{test_id}"]'

    def open(self, path):
        self.driver.get(f"{self.base_url}{path}")

    def scroll_into_view(self, element):
        self.driver.execute_script(
            """
            arguments[0].scrollIntoView({
                block: 'center',
                inline: 'nearest',
                behavior: 'instant'
            });
            """,
            element
        )

    def click(self, test_id):
        locator = self.locator(test_id)

        def click_when_ready(driver):
            try:
                element = EC.element_to_be_clickable(locator)(driver)

                if not element:
                    return False

                self.scroll_into_view(element)

                ready = driver.execute_script(
                    """
                    const element = arguments[0];
                    const rect = element.getBoundingClientRect();
                    const x = rect.left + rect.width / 2;
                    const y = rect.top + rect.height / 2;

                    const target = document.elementFromPoint(x, y);

                    return target !== null &&
                        (target === element || element.contains(target));
                    """,
                    element
                )

                if not ready:
                    return False

                element.click()
                return True

            except (
                ElementClickInterceptedException,
                StaleElementReferenceException
            ):
                return False

        self.wait.until(
            click_when_ready,
            message=f"Element not safely clickable: {test_id}"
        )

    def fill(self, test_id, value):
        element = self.wait.until(
            EC.visibility_of_element_located(self.locator(test_id))
        )

        self.scroll_into_view(element)
        element.clear()
        element.send_keys(str(value))

    def select(self, test_id, value):
        element = self.wait.until(
            EC.element_to_be_clickable(self.locator(test_id))
        )

        self.scroll_into_view(element)
        Select(element).select_by_value(value)

    def assert_visible(self, test_id):
        return self.wait.until(
            EC.visibility_of_element_located(self.locator(test_id))
        )

    def assert_url(self, path):
        self.wait.until(
            EC.url_to_be(f"{self.base_url}{path}")
        )

    def get_text(self, test_id):
        return self.assert_visible(test_id).text
