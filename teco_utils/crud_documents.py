import sys
import os 
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from teco_utils.open_document import open_document
from teco_utils.comunication_post import send_json

def create_document(title: str, 
                    name: str, 
                    topics: str, 
                    code: str, 
                    abstract: str,
                    dir: str,
                    ):
    # Rellenar datos de metadatos
    if dir != "":
        name = os.path.basename(dir)
    elif not name or name == "":
        extension = input("Extension:").removeprefix(".")
        name = ".".join([name.replace(" ","_").lower(), extension])
    else:
        name = name.strip().lower()
    if not abstract:
        abstract = input("Abstract:")
    if not code:
        code = input("Method of execution:")
    if not topics:
        topics = input("Topics:")
    clean_topics = [topic.strip() for topic in topics.lower().split(",")]
    
    metadata = {
        "title": title,
        "name" : name,
        "abstract": f"{title}: {abstract}" ,
        "execution": code,
        "topics": clean_topics
    }
    if dir != "":
        metadata["dir"] = dir
    # print(json.dumps(metadata, indent=4))
    try:
        r = send_json("/terminal/new", {"docs": [metadata]})
        print(r)
    except Exception as e:
        print("Ha ocurrido un error al conectar con Teco-server")
        return
    if r["status"] == "ok":
        if dir != "":
            open_document(r["dir"][0], "", 0)
        if dir == "":
            open_document(r["dir"][0], "", 2)
        print("Entrada guardada")
    else:
        print("Ha ocurrido un error al crear el documento")
        print(r["error"])

def delete_document(id: str, mode: bool):
    data = {
        "id": id,
        "safe": mode
    }
    try:
        r = send_json("/terminal/delete", data)
        return r["status"] != "error"
    except Exception as e:
        return False

def update_metadata_document(
                            id: str,
                            old_metadata: dict,
                            title: str, 
                            topics: str, 
                            code: str, 
                            abstract: str):
    if not title or title == "":
        title = input("Title: ").strip()
    if not abstract:
        abstract = input("Abstract: ").strip()
    if not code:
        code = input("Method of execution: ")
    if not topics:
        topics = input("Topics: ")
    clean_topics = [topic.strip() for topic in topics.lower().split(",")]
    
    old_metadata["title"]= title if (title != "" or title == None) else old_metadata["title"]
    
    old_metadata["abstract"] = f"{title}: {abstract}" if (abstract != "" or abstract == None) else old_metadata["abstract"]

    old_metadata["execution"]= "python"#code if (code != "" or code == None) else old_metadata["code"],
    
    old_metadata["topics"]= clean_topics if (clean_topics != [] or clean_topics == None) else old_metadata["clean_topics"]

    old_metadata["id"] = id
    try:
        return send_json("/terminal/update", old_metadata)
    except Exception as e:
        return False

def find_document(query: str, k=5):
    try:
        k = int(k)
    except Exception as e:
        k = 5
    data = {
        "search": query,
        "max": k
    }
    try:
        return send_json("/terminal/find", data)
    except Exception as e:
        return False

def get_document(id: str):
    data = {
        "id":id
    }
    try:
        return send_json("/terminal/get", data)
    except Exception as e:
        return False

def create_documents(dir):
    
    dir = os.path.abspath(dir)
    
    if os.path.exists(dir):
        
        data = {}
        with open(dir, "r") as f:
            data = json.load(f)
        r = send_json("/terminal/new", data)    
        
        if "dir" in r:    
            print("Success:")
            for i in range(len(r["dir"])):
                print(f"[{i+1}] - {r['dir'][i]}")
            
            print("Failed:")
            for i in range(len(r["error"])):
                print(f"[{i+1}] - {r['error'][i]}")
    else:
        print(f"Error eating the {dir} file")