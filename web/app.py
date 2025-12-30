from flask import Flask, render_template
import csv

app = Flask(__name__)

@app.route("/")
def dashboard():
    products = []
    with open("../data/availability_log.txt") as f:
        for line in f:
            time, name, status, price = line.strip().split("|")
            products.append({
                "time": time,
                "name": name,
                "status": status,
                "price": price
            })
    return render_template("dashboard.html", products=products)

if __name__ == "__main__":
    app.run(debug=True)
