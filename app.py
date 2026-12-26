import os
from flask import Flask

app = Flask(__name__)

DATA_FILE = os.path.join(
    os.getenv("DATA_DIR", "/data"),
    "visits.txt"
)

@app.route("/")
def hello():
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)

    count = 0

    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            count = int(f.read() or 0)

    count += 1

    with open(DATA_FILE, "w") as f:
        f.write(str(count))

    greeting = os.getenv(
        "GREETING",
        "Hello from Kubernetes Version 3"
    )

    return f"{greeting}! Visits: {count}\n"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
