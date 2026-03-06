# pages/base_page.py
import os, time, re
from typing import List
from selenium.webdriver.common.by import By
from selenium.webdriver import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, ElementClickInterceptedException
from config.settings import CONFIG
import time

def clean_text(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip())

class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = driver.wait
        self.ac = ActionChains(driver)

    # ---------- Navigation ----------
    def open(self, url: str):
        self.driver.get(url)

    # ---------- Waits ----------
    def visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))
    def clickable(self, locator):
        return self.wait.until(EC.element_to_be_clickable(locator))
    def presence(self, locator):
        return self.wait.until(EC.presence_of_element_located(locator))

    # ---------- Overlay/Consent ----------
    def close_overlays(self):
        candidates = [
            (By.XPATH, "//button[normalize-space()='Accept']"),
            (By.XPATH, "//button[contains(.,'Accept')]"),
            (By.XPATH, "//button[contains(.,'OK')]"),
            (By.XPATH, "//button[contains(.,'Got it')]"),
        ]
        for by, xp in candidates:
            try:
                self.driver.find_element(by, xp).click()
                time.sleep(0.2)
                break
            except Exception:
                pass

    # ---------- Scrolling/Highlight ----------
    def smooth_scroll_by(self, pixels: int):
        step = CONFIG.SCROLL_STEP
        pause = CONFIG.SCROLL_PAUSE
        direction = 1 if pixels >= 0 else -1
        remain = abs(pixels)
        while remain > 0:
            chunk = min(step, remain)
            self.driver.execute_script("window.scrollBy(0, arguments[0]);", direction * chunk)
            remain -= chunk
            time.sleep(pause if CONFIG.DEMO_MODE else 0.02)

    def scroll_into_center(self, el):
        self.driver.execute_script(
            "arguments[0].scrollIntoView({behavior:'smooth', block:'center'});", el)
        time.sleep(max(CONFIG.SCROLL_PAUSE, 0.35) if CONFIG.DEMO_MODE else 0.05)
        if CONFIG.DEMO_MODE:
            for _ in range(3):
                self.driver.execute_script("window.scrollBy(0, -70);")
                time.sleep(CONFIG.SCROLL_PAUSE)

    def pulse_highlight(self, el, cycles=2):
        if not CONFIG.DEMO_MODE:
            return
        try:
            orig = self.driver.execute_script("return arguments[0].getAttribute('style') || '';", el)
            for _ in range(cycles):
                self.driver.execute_script(
                    "arguments[0].setAttribute('style', arguments[0].getAttribute('style') + '; "
                    "outline: 4px solid yellow; outline-offset: 3px; transition: outline .15s ease;')", el)
                time.sleep(0.4 if CONFIG.SPEED == "slow" else 0.25)
                self.driver.execute_script(
                    "arguments[0].setAttribute('style', arguments[0].getAttribute('style') + '; "
                    "outline: 4px solid #ff4747; outline-offset: 3px; transition: outline .15s ease;')", el)
                time.sleep(0.4 if CONFIG.SPEED == "slow" else 0.25)
            self.driver.execute_script(
                "arguments[0].setAttribute('style', arguments[0].getAttribute('style') + '; "
                "outline: 4px solid yellow; outline-offset: 3px;')", el)
            time.sleep(0.6 if CONFIG.SPEED == "slow" else 0.35)
            self.driver.execute_script("arguments[0].setAttribute('style', arguments[1]);", el, orig)
        except Exception:
            pass

    def element_is_at_click_point(self, el) -> bool:
        return self.driver.execute_script("""
            const el = arguments[0];
            const r  = el.getBoundingClientRect();
            const cx = Math.floor(r.left + r.width/2);
            const cy = Math.floor(r.top  + r.height/2);
            const topEl = document.elementFromPoint(cx, cy);
            return el === topEl || el.contains(topEl);
        """, el)

    # ---------- Find helpers ----------
    def find(self, by, value):
        return self.driver.find_element(by, value)
    def finds(self, by, value) -> List:
        return self.driver.find_elements(by, value)

    # ---------- Click helpers ----------
    def safe_click(self, el):
        try:
            if not self.element_is_at_click_point(el):
                self.driver.execute_script("window.scrollBy(0, -120);")
                time.sleep(CONFIG.SCROLL_PAUSE if CONFIG.DEMO_MODE else 0.01)
            el.click()
        except ElementClickInterceptedException:
            try:
                link = el.find_element(By.XPATH, "./ancestor::a[1]")
                link.click()
            except Exception:
                self.driver.execute_script("arguments[0].click();", el)
        time.sleep(CONFIG.CLICK_PAUSE if CONFIG.DEMO_MODE else 0.02)

    # ---------- File IO ----------
    def ensure_dir(self, filepath: str):
        d = os.path.dirname(filepath)
        if d and not os.path.exists(d):
            os.makedirs(d, exist_ok=True)
    # ... existing imports and class BasePage ...

    # ---------- Window helpers ----------
    def current_handle(self) -> str:
        return self.driver.current_window_handle

    def switch_to_new_window(self, timeout: int = 10) -> str:
        """Switch to the newest window and return the previous main handle."""
        main = self.driver.current_window_handle
        end = time.time() + timeout
        while time.time() < end:
            handles = self.driver.window_handles
            if len(handles) > 1:
                for h in handles:
                    if h != main:
                        self.driver.switch_to.window(h)
                        return main
            time.sleep(0.2)
        raise TimeoutError("No new window appeared to switch to within timeout.")

    def switch_to_window(self, handle: str):
        self.driver.switch_to.window(handle)

    def close_current_window(self):
        self.driver.close()

    # ---------- Screenshot ----------
    def take_screenshot(self, name_prefix: str = "screenshot") -> str:
        from config.settings import CONFIG
        ts = int(time.time())
        self.ensure_dir(f"{CONFIG.SCREENSHOTS_DIR}/_placeholder")  # ensure dir
        path = f"{CONFIG.SCREENSHOTS_DIR}/{name_prefix}_{ts}.png"
        self.driver.save_screenshot(path)
        return path