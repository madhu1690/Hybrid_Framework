#config/settings.py
from dataclasses import dataclass
@dataclass
class DemoConfig:
    SPEED: str = "normal"  # "slow" | "normal" | "fast"
    BASE_URL: str = "https://www.zigwheels.com/"
    TIMEOUT: int = 10
    DEMO_MODE: bool = True  # pulse highlight, smooth scrolls, etc.

    # Task‑1 output
    OUTPUT_CSV: str = "outputs/upcoming_honda_bikes.csv"

    # Task‑2 output
    OUTPUT_USED_CARS_CSV: str = "outputs/used_cars_chennai_popular_models.csv"

    #Task‑3: screenshots directory
    SCREENSHOTS_DIR: str = "screenshots"

    @property
    def SCROLL_STEP(self): 
        return {"slow": 200, "normal": 400, "fast": 700}[self.SPEED]
    @property
    def SCROLL_PAUSE(self): 
        return {"slow": 0.35, "normal": 0.20, "fast": 0.10}[self.SPEED]
    @property
    def HOVER_PAUSE(self): 
        return {"slow": 0.90, "normal": 0.45, "fast": 0.20}[self.SPEED]
    @property
    def CLICK_PAUSE(self): 
        return {"slow": 1.10, "normal": 0.55, "fast": 0.25}[self.SPEED]

CONFIG = DemoConfig()


#It is the central configuration utility file that stores all global settings 
#                       and timing controls for the Selenium automation framework.



"""
👉 Import the dataclass decorator so we can use @dataclass to make our class simpler.
In short:
✔ No need to write __init__
✔ No need to write setters/getters
✔ No need to write __repr__
✔ Python auto‑creates everything
"""

"""
SCROLL_STEP : Defines how many pixels to scroll in each step when performing smooth scrolling actions.
SCROLL_PAUSE : Defines how long to pause (in seconds) between each scroll step to create a smooth scrolling effect.
HOVER_PAUSE : Defines how long to pause (in seconds) after performing a hover action to allow any hover-triggered UI changes to take effect.
CLICK_PAUSE : Defines how long to pause (in seconds) after performing a click action to allow any resulting UI changes to take effect.
@property : The use of @property decorators allows us to define these timing controls as dynamic properties that adjust based on the selected SPEED setting (slow, normal, fast). 
This way, we can easily control the overall speed of our automation by simply changing the SPEED value in one place.  
@propertyTurns a method into a read‑only attributeNo parenthesesYou access it like a variable
"""