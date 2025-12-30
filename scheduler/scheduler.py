import time
from config.settings import CHECK_INTERVAL_HOURS

def run_scheduler(task):
    while True:
        task()
        time.sleep(CHECK_INTERVAL_HOURS * 3600)
        print(f"Next check in {CHECK_INTERVAL_HOURS} hours...")