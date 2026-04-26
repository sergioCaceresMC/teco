import sys, os, json
from flask import (
    Flask, 
    Blueprint, 
    render_template, 
    request, 
    flash,
    redirect, 
    url_for, 
    jsonify
)

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.orders import (
    find_document, 
    new_document,
    get_document, 
    update_document,
    delete_document
)
from utils.create_document import create_document

terminal = Blueprint("terminal", __name__)

@terminal.route("/terminal/get", methods=["POST"])
def get_document_terminal():
    if request.method == "POST":
        data: dict = request.get_json()
        id = data["id"]
        resultado = get_document(id)
        return jsonify(resultado)
    # Retornar el template
    return render_template("error.html")

@terminal.route("/terminal/find", methods=["POST"])
def find_document_terminal():
    if request.method == "POST":
        data: dict = request.get_json()
        query = data["search"]
        if "max" in data.keys():
            k = data["max"]
        else:
            k = 5
        resultado = find_document(query, k)
        return jsonify(resultado)
    
    # Retornar el template
    return render_template("error.html")

@terminal.route("/terminal/update", methods=["POST"])
def update_document_terminal():
    try:
        data: dict = request.get_json()
        metadata = {
            "title": data["title"],
            "name" : data["name"],
            "execution": data["execution"],
            "topics": data["topics"],
            "dir": data["dir"]
        }
        if not update_document(data["id"], f"{data["title"]}\n{data["name"]}\n{data["abstract"]}", metadata): raise Exception("Error al actualizar los datos") 
        return jsonify({
            "status":"ok",
            "dir": data["dir"]
        }), 200
    except Exception as e:
        return jsonify({"status":"error"}), 500

@terminal.route("/terminal/delete", methods=["POST"])
def delete_document_terminal():
    try:
        data: dict = request.get_json()

        if "safe" in data:
            safe_mode = data["safe"]
        else:
            safe_mode = False
        
        if not delete_document(data["id"], safe_mode): 
            raise Exception("El documento no se borró")
        return jsonify({
            "status":"ok"
        }), 200
    except Exception as e:
        print(e)
        return jsonify({"status":"error"}), 500

@terminal.route("/terminal/new", methods=["POST"])
def new_document_terminal():
    try:
        data: dict = request.get_json()
        docs: list = data["docs"]
        docs_dir: list = []
        errors: list = []
        for doc in docs:
            try:
                dir = ""
                if not "dir" in doc:
                    dir = create_document(doc["name"], "# Write your code here")
                else:
                    dir = doc["dir"]
                metadata = {
                    "title": doc["title"],
                    "name" : doc["name"],
                    "execution": doc["execution"],
                    "topics": doc["topics"],
                    "dir": dir
                }

                if not dir: raise Exception("Error")
                docs_dir.append(dir)
                r = new_document(f"{doc["abstract"]}", metadata)
                print("Nombre:", doc["title"], "Status:", r)
                if not r: raise Exception("Error to create object")
            except Exception as e:
                errors.append(doc["title"])
        
        return jsonify({
            "status":"ok",
            "dir": docs_dir,
            "error": errors
        }), 200
    except Exception as e:
        return jsonify({"status":"error", "error": e}), 500
