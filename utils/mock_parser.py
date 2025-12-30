from bs4 import BeautifulSoup

def parse_mock_html(file_path):
    with open(file_path, encoding="utf-8") as f:
        soup = BeautifulSoup(f, "lxml")
    return soup
