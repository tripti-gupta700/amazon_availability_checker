def get_availability(soup):
    # Try common availability locations
    selectors = [
        {"id": "availability"},
        {"id": "availabilityInsideBuyBox"},
        {"id": "outOfStock"}
    ]

    for selector in selectors:
        div = soup.find("div", selector)
        if div:
            text = div.get_text(strip=True)
            if text:
                if "In stock" in text or "In Stock" in text:
                    return "IN STOCK"
                if "Currently unavailable" in text:
                    return "UNAVAILABLE"
                if "Out of stock" in text:
                    return "OUT OF STOCK"
                return text

    # Fallback: search globally
    page_text = soup.get_text().lower()
    if "in stock" in page_text:
        return "IN STOCK"
    if "currently unavailable" in page_text:
        return "UNAVAILABLE"

    return "NOT FOUND"
