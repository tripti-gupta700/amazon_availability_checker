import sys
import os
import time
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QGridLayout, QLineEdit, QTableWidget, QTableWidgetItem,
    QMessageBox, QHeaderView, QGroupBox, QScrollArea
)
from PyQt5.QtCore import QThread, pyqtSignal, Qt
from PyQt5.QtGui import QColor, QPixmap, QIcon

# --- Offline mode toggle ---
OFFLINE_MODE = True  # True for offline demo, False for live scraping
OFFLINE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "offline_pages")
IMAGES_DIR = os.path.join(OFFLINE_DIR, "images")  # optional product thumbnails

# Import backend logic
from scraper.product_scraper import fetch_product_page
from tracker.availability_tracker import get_availability
from tracker.price_tracker import get_price
from utils.logger import log_result


# ---------------- THREAD (Auto Scheduler) ---------------- #
class CheckerThread(QThread):
    update_signal = pyqtSignal(str, str, str)

    def __init__(self, name, url, interval, offline_file=None, image_file=None):
        super().__init__()
        self.name = name
        self.url = url
        self.interval = interval
        self.offline_file = offline_file
        self.image_file = image_file
        self.running = True

    def run(self):
        while self.running:
            try:
                soup = fetch_product_page(
                    self.url,
                    offline_file=self.offline_file if OFFLINE_MODE else None
                )
                if soup:
                    availability = get_availability(soup)
                    price = get_price(soup)
                    self.update_signal.emit(self.name, availability, price)
                    log_result(self.name, availability, price)
                else:
                    self.update_signal.emit(self.name, "Not Found", "PRICE NOT FOUND")
            except Exception as e:
                self.update_signal.emit(self.name, "Error", "PRICE NOT FOUND")
            time.sleep(self.interval)

    def stop(self):
        self.running = False


# ---------------- HELPER FUNCTIONS ---------------- #
def availability_item(text):
    """Returns QTableWidgetItem with emoji + color for availability"""
    emoji = "❔"
    bg_color = "#7f8c8d"  # grey

    text_lower = text.lower()
    if "in stock" in text_lower:
        emoji = "✅"
        bg_color = "#2ecc71"
    elif "out of stock" in text_lower:
        emoji = "❌"
        bg_color = "#e74c3c"
    elif "unavailable" in text_lower:
        emoji = "⚠️"
        bg_color = "#f39c12"

    item = QTableWidgetItem(f"{emoji} {text}")
    item.setBackground(QColor(bg_color))
    item.setForeground(QColor("white"))
    item.setTextAlignment(Qt.AlignCenter)
    return item


def price_item(price):
    item = QTableWidgetItem(str(price))
    item.setForeground(QColor("#ecf0f1"))
    item.setTextAlignment(Qt.AlignCenter)
    return item


# ---------------- GUI ---------------- #
class AmazonCheckerGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Amazon Availability Checker")
        self.setGeometry(200, 100, 850, 600)
        self.threads = []
        self.init_ui()

    def init_ui(self):
        layout = QGridLayout()
        self.setLayout(layout)

        # --- Title ---
        title = QLabel("Amazon Product Availability Dashboard")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #ecf0f1;")
        layout.addWidget(title, 0, 0, 1, 3, Qt.AlignCenter)

        # --- Input Panel ---
        input_group = QGroupBox("Add Product to Track")
        input_layout = QGridLayout()
        input_group.setLayout(input_layout)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Product Name")
        input_layout.addWidget(QLabel("Name:"), 0, 0)
        input_layout.addWidget(self.name_input, 0, 1)

        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Amazon Product URL (/dp/...)")
        input_layout.addWidget(QLabel("URL:"), 1, 0)
        input_layout.addWidget(self.url_input, 1, 1)

        self.offline_input = QLineEdit()
        self.offline_input.setPlaceholderText("Offline HTML filename (optional)")
        input_layout.addWidget(QLabel("Offline File:"), 2, 0)
        input_layout.addWidget(self.offline_input, 2, 1)

        self.image_input = QLineEdit()
        self.image_input.setPlaceholderText("Thumbnail image filename (optional)")
        input_layout.addWidget(QLabel("Image File:"), 3, 0)
        input_layout.addWidget(self.image_input, 3, 1)

        self.interval_input = QLineEdit()
        self.interval_input.setPlaceholderText("Check interval (seconds)")
        input_layout.addWidget(QLabel("Interval:"), 4, 0)
        input_layout.addWidget(self.interval_input, 4, 1)

        self.start_btn = QPushButton("Start Tracking")
        self.start_btn.clicked.connect(self.start_tracking)
        input_layout.addWidget(self.start_btn, 5, 0, 1, 2)

        layout.addWidget(input_group, 1, 0, 1, 3)

        # --- Table Panel ---
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["Product", "Image", "Availability", "Price", "Last Checked"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)

        # Scroll area for table
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.table)
        layout.addWidget(self.table, 2, 0, 1, 3)

    def start_tracking(self):
        name = self.name_input.text().strip()
        url = self.url_input.text().strip()
        offline_file = self.offline_input.text().strip() or None
        image_file = self.image_input.text().strip() or None
        interval = self.interval_input.text().strip()

        if not name or not url or not interval:
            QMessageBox.warning(self, "Error", "Fill all required fields")
            return

        try:
            interval = int(interval)
        except ValueError:
            QMessageBox.warning(self, "Error", "Interval must be a number")
            return

        row = self.table.rowCount()
        self.table.insertRow(row)
        # Product name
        self.table.setItem(row, 0, QTableWidgetItem(name))
        # Product image
        if image_file:
            img_path = os.path.join(IMAGES_DIR, image_file)
            if os.path.exists(img_path):
                icon = QIcon(QPixmap(img_path).scaled(50, 50))
                self.table.setItem(row, 1, QTableWidgetItem(icon, ""))
            else:
                self.table.setItem(row, 1, QTableWidgetItem("❔"))
        else:
            self.table.setItem(row, 1, QTableWidgetItem("❔"))

        # Start thread
        thread = CheckerThread(name, url, interval, offline_file, image_file)
        thread.update_signal.connect(lambda n, a, p, r=row: self.update_row(r, a, p))
        thread.start()
        self.threads.append(thread)

    def update_row(self, row, availability, price):
        self.table.setItem(row, 2, availability_item(availability))
        self.table.setItem(row, 3, price_item(price))
        self.table.setItem(row, 4, QTableWidgetItem(time.strftime("%H:%M:%S")))


# ---------------- RUN ---------------- #
if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Load dark theme
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    STYLE_PATH = os.path.join(BASE_DIR, "style.qss")
    if os.path.exists(STYLE_PATH):
        with open(STYLE_PATH, "r") as f:
            app.setStyleSheet(f.read())

    window = AmazonCheckerGUI()
    window.show()
    sys.exit(app.exec_())
