import csv

def read_products(csv_file):
    products = []
    with open(csv_file, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            products.append({
                "name": row["product_name"],
                "url": row["product_url"]
            })
    return products

def write_products(products, csv_file):
    with open(csv_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["product_name", "product_url"])
        for product in products:
            writer.writerow([product["name"], product["url"]])