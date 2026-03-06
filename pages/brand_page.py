# pages/brand_page.py
import csv, os, time
from typing import List, Dict
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from pages.base_page import BasePage, clean_text
from config.settings import CONFIG

class BrandPage(BasePage):
    HEADER_UPCOMING = (By.XPATH,
        "//*[self::h1 or self::h2][contains(translate(.,'UPCOMING','upcoming'),'upcoming')]")

    def wait_for_upcoming_header(self):
        try:
            self.presence(self.HEADER_UPCOMING)
        except TimeoutException:
            self.presence((By.XPATH, "//body"))
        time.sleep(1)

    def extract_upcoming_bikes(self) -> List[Dict]:
        # Cards / tiles detection similar to your original approach
        rows = []
        cards = self.driver.find_elements(By.XPATH, "//li[contains(@class,'modelItem')]")
        if not cards:
            cards = self.driver.find_elements(
                By.XPATH, "//li | //div[contains(@class,'modelItem') or contains(@class,'upcoming')]"
            )

        for card in cards:
            # name
            name = ""
            for xp in [".//h3", ".//h2", ".//a[contains(@href,'bike')][1]"]:
                try:
                    txt = clean_text(card.find_element(By.XPATH, xp).text)
                    if txt:
                        name = txt
                        break
                except Exception:
                    pass

            # price
            price = ""
            for xp in [
                ".//*[contains(.,'Lakh') or contains(.,'₹') or contains(.,'Rs')][1]",
                ".//span[contains(.,'Lakh') or contains(.,'₹') or contains(.,'Rs')][1]",
            ]:
                try:
                    txt = clean_text(card.find_element(By.XPATH, xp).text)
                    if txt:
                        price = txt
                        break
                except Exception:
                    pass

            # expected launch
            launch = ""
            for xp in [
                ".//*[contains(translate(.,'LAUNCH','launch'),'launch')][1]",
                ".//*[contains(.,'Expected') and contains(.,'Launch')][1]",
            ]:
                try:
                    txt = clean_text(card.find_element(By.XPATH, xp).text)
                    if txt:
                        launch = txt
                        break
                except Exception:
                    pass

            if name:
                rows.append({"Bike Name": name, "Price (as shown)": price, "Expected Launch": launch})
        return rows

    def save_to_csv(self, rows: List[Dict], filepath: str = None):
        filepath = filepath or CONFIG.OUTPUT_CSV
        self.ensure_dir(filepath)
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["Bike Name", "Price (as shown)", "Expected Launch"])
            w.writeheader()
            w.writerows(rows)
        return filepath