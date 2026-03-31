import sys, os
from flask import Flask, Blueprint, render_template, request, flash, redirect, url_for

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.orders import find_document, new_document 
from utils.create_document import create_document

web = Blueprint("documents", __name__)

@web.route("/")
def home_url():
    return render_template("home.html")

@web.route("/find", methods=["POST"])
def find_document_url():
    if request.method == "POST":
        try:
            data: dict = request.get_json()
            query = data["search"]
            if "max" in data.keys():
                k = data["max"]
            else:
                k = 5
        except Exception as e:
            query = request.form.get("search", "")
            k_value = request.form.get("k")
            k = int(k_value) if k_value and k_value.strip() else 5
        resultado = find_document(query, k)
        return render_template("results.html", results=resultado)
    
    # Retornar el template
    return render_template("error.html")

@web.route("/update", methods=["PUT"])
def update_document_url():
    # Obtenemos el json 
    data = request.get_json()
    argumentos = [data["order"],data["query"],data["max"]]
    flash("Entrada actualizada con éxito")
    return render_template("query.html")

@web.route("/delete", methods=["DELETE"])
def delete_document_url():
    return render_template("query.html")

@web.route("/new", methods=["GET","POST"])
def new_document_url():
    if request.method == "GET":
        return render_template("query.html")
    try:
        title = request.form.get("name", "").strip()
        content = request.form.get("content", "")
        abstract = request.form.get("abstract","A generic description")
        topic: str = request.form.get("topics", "")
        clean_topics = [element.strip() for element in topic.lower().split(",")]
        name = title.replace(" ","_")
        dir = create_document(name, content)
        metadata = {
            "title": title,
            "name" : name,
            "execution": request.form.get("execution-code"),
            "topics": clean_topics,
            "dir": dir
        }
        if not dir: raise Exception("Error")
        #print(title,"\n",abstract,"\n",content)
        flash("Documento creado correctamente")
        new_document(f"{title}\n{abstract}", metadata)
        return redirect(url_for("documents.home_url"))
    except Exception as e:
        flash("Ha ocurrido un error")
        return redirect(url_for("documents.home_url"))
