import os, sys
from flask import Flask, request, jsonify

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), ".")))

from routes.web_route import web
from routes.terminal_route import terminal

app = Flask(__name__)
app.secret_key = b'_5#y2L"F4Q8z\n\xec]/'

@app.route("/control", methods=["POST"])
def control():
    data = request.get_json()

    if data and data.get("action") == "off":
        os._exit(0)

    return jsonify({"status": "no action"}), 400

app.register_blueprint(web)
app.register_blueprint(terminal)