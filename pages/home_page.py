# pages/home_page.py
from selenium.webdriver.common.by import By
from pages.base_page import BasePage

class HomePage(BasePage):
    NEW_BIKES = (By.XPATH, "//span[normalize-space()='NEW BIKES']")
    UPCOMING_BIKES = (By.XPATH, "//a[contains(@data-track-label,'nav-upcoming-bikes')]")

    def open_home(self):
        from config.settings import CONFIG
        self.open(CONFIG.BASE_URL)
        self.close_overlays()

    def go_to_upcoming_bikes(self):
        new_bikes = self.visible(self.NEW_BIKES)
        self.ac.move_to_element(new_bikes).pause(0.5).perform()
        upcoming = self.clickable(self.UPCOMING_BIKES)
        self.ac.move_to_element(upcoming).pause(0.4).click().perform()
        self.presence((By.XPATH, "//*[self::h1 or self::h2][contains(translate(.,'UPCOMING','upcoming'),'upcoming')]"))