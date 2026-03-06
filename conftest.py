# conftest.py
import os
import time
import platform
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from config.settings import CONFIG

from pages.home_page import HomePage
from pages.used_cars_page import UsedCarsPage
from pages.upcoming_bikes_page import UpcomingBikesPage

# ---------------------------------------------------------
#  Report file naming (timestamped)
# ---------------------------------------------------------
def _timestamp():
    return time.strftime("%Y%m%d_%H%M%S")

def pytest_configure(config):
    """
    - Ensure reports dir exists
    - Point pytest-html to timestamped report
    - Add environment metadata for pytest-metadata
    """
    os.makedirs("reports", exist_ok=True)
    # If user gave --html on CLI, keep it; else set a default path
    if not config.option.htmlpath:
        # For pytest-html>=4, the option is "config.option.htmlpath" and expects a Path-like
        config.option.htmlpath = os.path.join("reports", f"report_{_timestamp()}.html")

    # Add metadata that shows up in the report header (pytest-metadata)
    md = getattr(config, "_metadata", {})
    md["Base URL"] = CONFIG.BASE_URL
    md["Speed"] = CONFIG.SPEED
    md["Demo Mode"] = str(CONFIG.DEMO_MODE)
    md["OS"] = platform.platform()
    md["Python"] = platform.python_version()
    md["Browser"] = "Chrome"
    config._metadata = md  # reassign in case dict was replaced

def pytest_html_report_title(report):
    report.title = "ZigWheels – Selenium POM Automation Report"

# ---------------------------------------------------------
#  DRIVER FIXTURE (SESSION SCOPE)
# ---------------------------------------------------------
@pytest.fixture(scope="session")
def driver():
    """Creates Chrome driver once per pytest session."""
    chrome_options = Options()
    chrome_options.add_argument("--disable-notifications")
    chrome_options.add_argument("--start-maximized")

    prefs = {"profile.default_content_setting_values.notifications": 2}
    chrome_options.add_experimental_option("prefs", prefs)

    # optional headless support
    if os.environ.get("HEADLESS") == "1":
        chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--window-size=1920,1080")

    dr = webdriver.Chrome(options=chrome_options)
    dr.wait = WebDriverWait(dr, CONFIG.TIMEOUT)
    yield dr

    # TEARDOWN
    try:
        if len(dr.window_handles) > 1:
            dr.close()
            dr.switch_to.window(dr.window_handles[0])
    except Exception:
        pass
    dr.quit()

# ---------------------------------------------------------
#  AUTO‑SCREENSHOT ON TEST FAILURE (attach to HTML)
# ---------------------------------------------------------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    On test failure:
    - Save a screenshot to /screenshots
    - Attach the image to the pytest-html report
    """
    outcome = yield
    report = outcome.get_result()

    if report.when == "call":
        # Make sure 'extra' exists (pytest-html)
        extra = getattr(report, "extra", [])
        driver = item.funcargs.get("driver", None)

        if driver and report.failed:
            os.makedirs(CONFIG.SCREENSHOTS_DIR, exist_ok=True)
            filename = f"{item.name}_{_timestamp()}.png"
            path = os.path.join(CONFIG.SCREENSHOTS_DIR, filename)
            try:
                driver.save_screenshot(path)
                # Attach to html report
                try:
                    from pytest_html import extras
                    extra.append(extras.image(path, mime_type="image/png"))
                except Exception:
                    # Older/newer versions: fall back to attaching as file
                    extra.append(pytest_html.extras.png(path))  # type: ignore
                print(f"\n📸 Screenshot saved on failure: {path}")
            except Exception as e:
                print(f"\n⚠️ Failed to capture screenshot: {e}")

        report.extra = extra

# ---------------------------------------------------------
#  PAGE FIXTURES
# ---------------------------------------------------------
@pytest.fixture
def home(driver):
    return HomePage(driver)

@pytest.fixture
def auth_google(driver):
    from pages.auth_google_page import AuthGooglePage
    return AuthGooglePage(driver)

@pytest.fixture
def used_cars(driver):
    return UsedCarsPage(driver)

@pytest.fixture
def upcoming_bikes(driver):
    return UpcomingBikesPage(driver)
