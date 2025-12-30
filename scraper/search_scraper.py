import requests
from bs4 import BeautifulSoup
from config.headers import HEADERS

def search_product(product_name):
    query = product_name.replace(" ", "+")
    url = f"https://www.amazon.in/s?k={query}"

    response = requests.get(url, headers=HEADERS, timeout=10)

    if response.status_code != 200:
        return None

    soup = BeautifulSoup(response.text, "lxml")

    # Find all product links
    links = soup.find_all("a", href=True)

    for link in links:
        href = link["href"]

        # Amazon product URLs always contain '/dp/'
        if "/dp/" in href:
            return "https://www.amazon.in" + href.split("?")[0]

    return None

def fetch_product_page(url):
    response = requests.get(url, headers=HEADERS, timeout=10)

    if response.status_code != 200:
        return None

    return BeautifulSoup(response.text, "lxml")