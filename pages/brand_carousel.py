# pages/brand_carousel.py
import time
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from pages.base_page import BasePage
from config.settings import CONFIG


class BrandCarousel(BasePage):
    """
    Lean BrandCarousel based on diagnostics:
      - Root section: h2 'Search Bikes by Top Brands'
      - Brand locator: <a href*="brand-name"> containing an <img>
    """

    ROOT_XPATH = "//h2[contains(.,'Search Bikes by Top Brands')]/ancestor::*[self::section or self::div][1]"

    def __init__(self, driver, root_section=None):
        super().__init__(driver)
        self.root = root_section or self._find_root()

    def _find_root(self):
        try:
            section = self.find(By.XPATH, self.ROOT_XPATH)
            # Optional: keep the UI stable for click
            self.scroll_into_center(section)
            return section
        except NoSuchElementException:
            print("[Carousel] Root section NOT found for 'Search Bikes by Top Brands'")
            return None

    def _brand_img_by_href(self, brand_name: str):
        """
        Winner from diagnostics:
          .//a[contains(@href,'<brand>')][.//img]//img
        """
        if not self.root:
            return None
        xp = f".//a[contains(@href,'{brand_name.lower()}')][.//img]//img"
        try:
            return self.root.find_element(By.XPATH, xp)
        except NoSuchElementException:
            return None

    def click_brand(self, brand_name: str) -> bool:
        """
        Clicks the brand image inside the 'Search Bikes by Top Brands' carousel.
        Returns True if clicked, else False.
        """
        print(f"[Carousel] Clicking brand: {brand_name}")
        img = self._brand_img_by_href(brand_name)
        if not img:
            print(f"[Carousel] Brand image NOT found via href contains: {brand_name.lower()}")
            return False

        # Position & visual feedback for stability and demo runs
        self.scroll_into_center(img)
        self.smooth_scroll_by(-220)  # avoid sticky headers overlap
        self.ac.move_to_element(img).pause(CONFIG.HOVER_PAUSE).perform()
        self.pulse_highlight(img, cycles=1)
        time.sleep(CONFIG.CLICK_PAUSE)

        self.safe_click(img)
        time.sleep(5)
        print(f"[Carousel] Clicked brand: {brand_name}")
        return True