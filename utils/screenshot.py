from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from datetime import datetime
import time
import os

def take_screenshot(url, product_name):
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=options)
    driver.get(url)
    time.sleep(5)

    if not os.path.exists("screenshots"):
        os.makedirs("screenshots")

    filename = f"screenshots/{product_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    driver.save_screenshot(filename)
    driver.quit()

    return filename
