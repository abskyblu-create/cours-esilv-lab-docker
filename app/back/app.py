import os
import sys
from flask import Flask
from flask_cors import CORS
from datetime import datetime

if "CURRENT_ENVIRONMENT" not in os.environ:
    print("===================================================================", file=sys.stderr)
    print("[ERROR] Missing value for CURRENT_ENVIRONMENT environment variable.", file=sys.stderr)
    print("[ERROR] Please specify it when you start the container.", file=sys.stderr)
    print("===================================================================", file=sys.stderr)
    sys.exit(1)

LOG_DIR = "/app/logs"
LOG_FILE = os.path.join(LOG_DIR, "my-messages.log")

os.makedirs(LOG_DIR, exist_ok=True)

app = Flask(__name__)
CORS(app)


@app.route("/")
def default():
    return {
        "time": str(datetime.now()),
        "environment": os.environ["CURRENT_ENVIRONMENT"],
        "hostname": os.uname()[1],
        "result": "UPDATED"
    }


@app.route("/get/<name>")
def get_value(name):
    return {
        "time": str(datetime.now()),
        "environment": os.environ["CURRENT_ENVIRONMENT"],
        "hostname": os.uname()[1],
        "result": name
    }


@app.route("/write/<something>")
def write_value(something):
    os.makedirs(LOG_DIR, exist_ok=True)

    with open(LOG_FILE, "a") as f:
        f.write(f"{something}\n")

    return {
        "status": "ok",
        "written": something,
        "file": LOG_FILE
    }


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
