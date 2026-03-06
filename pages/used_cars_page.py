
# pages/used_cars_page.py
import time
import csv
from typing import List

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage
from config.settings import CONFIG


class UsedCarsPage(BasePage):
    """
    Task-2 POM (simplified to the locators that matched in your run):
    Home → More → Used Cars → enter 'Chennai' → click first suggestion → scroll to Popular Models → collect → save CSV.
    """

    # --- Navigation (use 'More' path explicitly) ---
    MORE_MENU = (By.XPATH, "//span[normalize-space()='More' or normalize-space()='MORE']")
    USED_CARS_UNDER_MORE = (
        By.XPATH,
        "//li[.//span[normalize-space()='More' or normalize-space()='MORE']]//a[normalize-space()='Used Cars']"
    )

    # --- City input & suggestion (from logs) ---
    CITY_INPUT = (By.ID, "gs_input5")
    FIRST_SUGGESTION = (By.XPATH, "/html/body/ul[4]/li[1]/a[1]")

    # --- Popular Models (as per your passing run) ---
    # 1) Prefer a semantic section if present (more reliable scroll target)
    POPULAR_MODELS_SECTION = (By.XPATH, "//h3[contains(.,'Popular Models')]/following::*[self::div or self::ul][1]")
    # 2) Fallback: labels anywhere (your working pattern)
    LABELS_ANYWHERE = (By.XPATH, "//label[@for and (contains(@for,'bycarid') or contains(@for,'popular'))]")

    # ---------------------------
    # Navigation
    # ---------------------------
    def open_used_cars_from_home(self):
        """Hover 'More' and click 'Used Cars'."""
        self.close_overlays()
        more = self.visible(self.MORE_MENU)
        self.ac.move_to_element(more).pause(0.4 if CONFIG.DEMO_MODE else 0.05).perform()
        used_in_more = self.clickable(self.USED_CARS_UNDER_MORE)
        self.scroll_into_center(used_in_more)
        self.safe_click(used_in_more)
        time.sleep(CONFIG.CLICK_PAUSE)

    # ---------------------------
    # City selection
    # ---------------------------
    def enter_city_and_select_first(self, city: str = "Chennai") -> bool:
        """Type city and click the first suggestion (absolute path)."""
        box = self.visible(self.CITY_INPUT)
        self.scroll_into_center(box)
        self.pulse_highlight(box, cycles=1)
        box.clear()
        box.send_keys(city)
        time.sleep(0.8 if CONFIG.DEMO_MODE else 0.2)

        clicked = False
        try:
            sug = WebDriverWait(self.driver, 5).until(EC.element_to_be_clickable(self.FIRST_SUGGESTION))
            self.scroll_into_center(sug)
            self.safe_click(sug)
            clicked = True
        except Exception:
            pass  # Some pages auto-apply even without clicking suggestion

        time.sleep(1.2 if CONFIG.DEMO_MODE else 0.3)
        return clicked

    # ---------------------------
    # Scroll helper
    # ---------------------------
    def scroll_to_popular_models(self, max_steps: int = 20) -> None:
        """
        Ensure the Popular Models region is in view before scraping.
        Strategy:
          1) If semantic section is found, scroll into center.
          2) Else progressively scroll down until labels appear or steps exhausted.
        """
        # Try semantic section first
        try:
            section = self.driver.find_element(*self.POPULAR_MODELS_SECTION)
            self.scroll_into_center(section)
            time.sleep(CONFIG.SCROLL_PAUSE)
            return
        except Exception:
            pass

        # Progressive scroll: look for labels while scrolling down
        for _ in range(max_steps):
            labels = self.driver.find_elements(*self.LABELS_ANYWHERE)
            if labels:
                # Scroll the first label into view (ensures text is rendered)
                try:
                    self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", labels[0])
                    time.sleep(CONFIG.SCROLL_PAUSE)
                except Exception:
                    pass
                return
            # Move down by viewport-ish chunks (using your BasePage smooth scroll)
            self.smooth_scroll_by(600)

        # As a last nudge: bring bottom of page, then back a bit
        try:
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(CONFIG.SCROLL_PAUSE)
            self.smooth_scroll_by(-300)
        except Exception:
            pass

    # ---------------------------
    # Popular Models extraction
    # ---------------------------
    def collect_popular_models(self) -> List[str]:
        """
        Scroll to Popular Models, then extract label texts (deduplicated, ordered).
        """
        self.scroll_to_popular_models()

        models: List[str] = []
        try:
            label_els = self.driver.find_elements(*self.LABELS_ANYWHERE)
            for el in label_els:
                # Center and read text to ensure it's rendered
                try:
                    self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
                    time.sleep(0.05)
                except Exception:
                    pass
                txt = (el.text or "").strip()
                if txt:
                    models.append(txt)
        except Exception:
            pass

        # Deduplicate while preserving order
        seen = set()
        unique_models = []
        for m in models:
            if m not in seen:
                seen.add(m)
                unique_models.append(m)
        return unique_models

    # ---------------------------
    # CSV
    # ---------------------------
    def save_models_to_csv(self, models: List[str], filepath: str = None) -> str:
        filepath = filepath or CONFIG.OUTPUT_USED_CARS_CSV
        self.ensure_dir(filepath)
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Model"])
            for m in models:
                w.writerow([m])
        return filepath
    
'''
It navigates via More → Used Cars, enters “Chennai” in the city field (id="gs_input5"), 
clicks the first autocomplete suggestion, then scrapes Popular Models by reading labels 
matched via a simple XPath pattern. Finally, it deduplicates the names and saves them to CSV 
at the configured output path.

'''