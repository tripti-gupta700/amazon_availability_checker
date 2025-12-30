from datetime import datetime

def log_result(product, status, price):
    with open("data/availability_log.txt", "a") as f:
        f.write(
            f"{datetime.now()} | {product} | {status} | {price}\n"
        )

    