import sys, os
from flask import Flask, Blueprint, render_template, request, jsonify

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.read_document import read_document
from utils.orders import find_document

web = Blueprint("documents", __name__)

@web.route("/")
def home_url():
    return render_template("home.html")

@web.route("/web/find", methods=["POST"])
def find_url():
    query = request.form.get("search", "")
    elements = find_document(query, 15)
    
    return render_template("partials/_find.html", elements=elements)

@web.route("/web/get", methods=["POST"])
def get_url():
    
    data = request.get_json()
    dir = data.get("dir")


    print(dir)
    content = read_document(dir)
    return render_template("partials/_get.html", content=content)
