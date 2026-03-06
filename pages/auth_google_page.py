# pages/auth_google_page.py
import time
from typing import Tuple
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage
from config.settings import CONFIG


class AuthGooglePage(BasePage):
    """
    Unified POM for:
      1) ZigWheels auth (open login modal, click 'Continue with Google')
      2) Google OAuth popup (enter email, click Next, capture error)

    It also provides window-switching utilities so the entire flow
    can be executed from this single class.
    """

    # ------------------------------
    # ZigWheels (main window)
    # ------------------------------
    LOGIN_ICON      = (By.XPATH, "//div[@id='des_lIcon']")
    GOOGLE_BUTTON   = (By.XPATH, "//div[contains(@class,'googleSignIn')]")

    # ------------------------------
    # Google OAuth (popup window)
    # ------------------------------
    EMAIL_INPUT     = (By.ID, "identifierId")
    NEXT_BTN        = (By.ID, "identifierNext")

    # Error message locators – robust fallbacks for Google’s DOM
    ERROR_PRIMARY   = (By.XPATH, "//div[contains(@class,'o6cuMc')]")
    ERROR_ASSERTIVE = (By.XPATH, "//*[@aria-live='assertive' and string-length(normalize-space())>0]")
    ERROR_CONTAINER = (By.XPATH, "//div[contains(@class,'Ee6h0d') or contains(@class,'GQ8Pzc') or contains(@class,'LXRPh')]//*[string-length(normalize-space())>0]")


    # ------------------------------
    # ZigWheels actions (main window)
    # ------------------------------
    def open_login_modal(self) -> None:
        """Open the ZigWheels login modal (click header login icon)."""
        self.close_overlays()
        icon = self.visible(self.LOGIN_ICON)
        self.scroll_into_center(icon)
        self.safe_click(icon)
        time.sleep(CONFIG.CLICK_PAUSE)

    def click_continue_with_google(self) -> None:
        """Click the 'Continue with Google' button inside the login modal."""
        gbtn = self.clickable(self.GOOGLE_BUTTON)
        self.scroll_into_center(gbtn)
        self.safe_click(gbtn)
        time.sleep(CONFIG.CLICK_PAUSE)

    # ------------------------------
    # Window helpers
    # ------------------------------
    def switch_to_google_popup(self, timeout: int = 5) -> str:
        """
        Switch to the new Google OAuth window and return the main handle.
        Use switch_back_to(handle) to return later.
        """
        return self.switch_to_new_window(timeout=timeout)

    def switch_back_to(self, handle: str) -> None:
        """Switch back to the given window handle."""
        self.switch_to_window(handle)

    # ------------------------------
    # Google actions (popup window)
    # ------------------------------
    def google_wait_loaded(self, timeout: int = 5) -> None:
        """Wait until the Google email input is visible."""
        self.wait.until(EC.visibility_of_element_located(self.EMAIL_INPUT))

    def google_enter_email(self, email: str) -> None:
        """Type email into Google email field."""
        box = self.visible(self.EMAIL_INPUT)
        self.scroll_into_center(box)
        box.clear()
        box.send_keys(email)

    def google_click_next(self) -> None:
        """Click the Next button on Google login."""
        self.clickable(self.NEXT_BTN).click()

    def google_capture_error_text(self) -> str:
        """
        Capture Google’s error message using robust fallbacks:
          1) Primary class
          2) aria-live region
          3) Other known containers
        Returns "" if nothing is found.
        """
        # Try 1: primary class
        try:
            el = self.visible(self.ERROR_PRIMARY)
            return (el.text or "").strip()
        except Exception:
            pass

        # Try 2: aria-live region
        try:
            el = self.visible(self.ERROR_ASSERTIVE)
            return (el.text or "").strip()
        except Exception:
            pass

        # Try 3: broader container patterns
        try:
            el = self.visible(self.ERROR_CONTAINER)
            return (el.text or "").strip()
        except Exception:
            pass

        return ""



    # ------------------------------
    # High-level convenience flow
    # ------------------------------
    def sign_in_with_google_and_get_error(self, email: str) -> Tuple[str, str]:
        """
        Full Task-3 journey:
          - Open login modal
          - Click 'Continue with Google'
          - Switch to popup
          - Enter email, click Next
          - Capture error + take screenshot
          - Close popup, switch back
        Returns: (error_text, screenshot_path)
        """
        # Step 1: open modal & click Google
        self.open_login_modal()
        self.click_continue_with_google()

        # Step 2: switch to popup
        main = self.current_handle()
        self.switch_to_google_popup(timeout=10)

        # Step 3: Google actions
        self.google_wait_loaded()
        self.google_enter_email(email)
        self.google_click_next()
        time.sleep(0.8 if CONFIG.DEMO_MODE else 0.2)

        # Step 4: capture error & screenshot
        error = self.google_capture_error_text()
        shot = self.take_screenshot("google_error")

        # Step 5: close popup & return
        self.close_current_window()
        self.switch_back_to(main)

        return error, shot