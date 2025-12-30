import os
from bs4 import BeautifulSoup
import requests
from config.headers import HEADERS

OFFLINE_MODE = False   # toggle here

OFFLINE_DIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "offline_pages"
)

def normalize_url(url: str) -> str:
    url = url.strip()
    if url.startswith("amazon."):
        url = "https://" + url
    elif not url.startswith("http"):
        url = "https://" + url
    return url


def fetch_product_page(url, offline_file=None):

    if OFFLINE_MODE and offline_file:
        path = os.path.join(OFFLINE_DIR, offline_file)
        with open(path, "r", encoding="utf-8") as f:
            return BeautifulSoup(f.read(), "lxml")

    # online mode
    url = normalize_url(url)
    response = requests.get(url, headers=HEADERS, timeout=10)
    response.raise_for_status()
    return BeautifulSoup(response.text, "lxml")