from scraper.search_scraper import search_product
from scraper.product_scraper import fetch_product_page
from tracker.availability_tracker import get_availability
from tracker.price_tracker import get_price
from utils.csv_handler import read_products
from utils.logger import log_result
from utils.screenshot import take_screenshot
from utils.mock_parser import parse_mock_html

def run():
    products = read_products("data/products.csv")

    for product in products:
        name = product["name"]
        url = product.get("url")

        print(f"\n🔍 Checking: {name}")

        if not url:
            url = search_product(name)
            if not url:
                print("❌ Product not found via search")
                continue

        soup = fetch_product_page(url)
        if not soup:
            print("❌ Unable to fetch product page")
            continue

        availability = get_availability(soup)
        price = get_price(soup)

        print(f"📦 Availability: {availability}")
        print(f"💰 Price: ₹{price}")

        log_result(name, availability, price)
        screenshot = take_screenshot(url, name)
        print(f"📸 Screenshot saved: {screenshot}")
        USE_OFFLINE_DEMO = False  # Set True for exam

        if USE_OFFLINE_DEMO:
            soup = parse_mock_html("mock_data/sample_product.html")
        else:
            soup = fetch_product_page(url)


if __name__ == "__main__":
    run()
