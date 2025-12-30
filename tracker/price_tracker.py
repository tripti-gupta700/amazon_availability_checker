def get_price(soup):
    """
    Extract product price from Amazon product page
    Works for both online and offline HTML
    """

    if not soup:
        return "PRICE NOT FOUND"

    
    price_spans = soup.select("span.a-offscreen")

    for span in price_spans:
        price_text = span.get_text(strip=True)

        # Valid price check
        if "₹" in price_text:
            return price_text.replace("₹", "").replace(",", "").strip()

    price_ids = [
        "priceblock_ourprice",
        "priceblock_dealprice",
        "priceblock_saleprice"
    ]

    for pid in price_ids:
        price = soup.find("span", id=pid)
        if price:
            return price.get_text(strip=True).replace("₹", "").replace(",", "")

   
    deal_price = soup.select_one("span.a-price span.a-offscreen")
    if deal_price:
        return deal_price.get_text(strip=True).replace("₹", "").replace(",", "")

    return "PRICE NOT FOUND"
