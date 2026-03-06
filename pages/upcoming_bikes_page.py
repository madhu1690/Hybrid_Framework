# pages/upcoming_bikes_page.py
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait as Wait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time


from pages.base_page import BasePage
from pages.brand_carousel import BrandCarousel


class UpcomingBikesPage(BasePage):
    """
    Page object for the 'Upcoming Bikes' page.
    - Click the 'Upcoming Bikes Under 5 Lakhs' filter (exact text/href observed)
    - Navigate to a specific brand via the brand carousel
    """

    # Use precise, stable locators based on your observed text & href
    UNDER5_BY_TEXT = (By.XPATH, "//a[normalize-space(.)='Upcoming Bikes Under 5 Lakhs']")
    UNDER5_BY_HREF = (By.XPATH, "//a[contains(@href, '/upcoming-bikes-between-2-to-5-Lakhs')]")

    def _find_under5(self, timeout: float = 3):
        """Return the clickable 'Under 5 Lakhs' link using either text or href."""
        try:
            return Wait(self.driver, timeout).until(
                EC.element_to_be_clickable(self.UNDER5_BY_TEXT)
            )
        except TimeoutException:
            # Fallback to href-based locator if text changes subtly but URL stays
            try:
                return Wait(self.driver, timeout).until(
                    EC.element_to_be_clickable(self.UNDER5_BY_HREF)
                )
            except TimeoutException:
                return None

    def click_under_5_lakh_if_present(self) -> bool:
        """Click the 'Upcoming Bikes Under 5 Lakhs' link if present."""
        print("[Under5] Searching for 'Upcoming Bikes Under 5 Lakhs' link")

        link = self._find_under5(timeout=3)
        if not link:
            print("[Under5] Link NOT found")
            return False

        # Diagnostics
        try:
            txt = (link.text or "").strip()
            href = (link.get_attribute("href") or "").strip()
            print(f"[Under5] Link text: '{txt}', href: '{href}'")
        except Exception:
            pass

        self.scroll_into_center(link)
        self.pulse_highlight(link, cycles=1)
        self.safe_click(link)
        print("[Under5] Clicked successfully")
        return True

    def go_to_brand(self, brand_name: str) -> bool:
        """Click the given brand in the brand carousel."""
        print(f"[Brand] Attempting to click brand: {brand_name}")
        ok = BrandCarousel(self.driver).click_brand(brand_name)
        time.sleep(3)  # Allow time for navigation
        print(f"[Brand] Click brand '{brand_name}' -> {'OK' if ok else 'FAILED'}")
        return ok