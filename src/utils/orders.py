import sys
import os
import logging
from langchain_community.embeddings import HuggingFaceEmbeddings

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.db_crud import (
    get_database, 
    add_data, 
    find_data, 
    remove_data, 
    get_data,
    update_data
)

MODEL_PATH: str = str(os.getenv("MODEL_PATH"))
MODEL_DEVICE: str = str(os.getenv("DEVICE", 'cpu'))
logger = logging.getLogger(__name__)


db = None

def init_system():
    global db
    try:
        embeddings = HuggingFaceEmbeddings(
            model_name=MODEL_PATH,
            model_kwargs={'device': MODEL_DEVICE},
            encode_kwargs={'normalize_embeddings': True}
        )
        db = get_database(embeddings)
    except Exception as e:
        logger.error(e)
        return

def find_document(query, k=5):
    global db
    if db is None:
        print("Error: Base de datos no inicializada")
        return []  # Retorna lista vacía en lugar de None
    result = find_data(db, query, k)
    results = []
    for element, score in result:
        results.append(
            {
                "metadata": element.metadata,
                "id": element.id,
                "document": element.page_content,
                "relevance": score
            }
        )
    return results

def new_document(
        description: str, 
        metadata: dict = {
            "title": "Título",
            "name": "nombre_del_documento_con_extensión.py",
            "dir": "C:\\Users\\miran\\Desktop\\Carpetas\\waca-workspace\\prueba.py",
            "code": "python",
        },
    ):
    return add_data(db, content=description, metadata=metadata)

def delete_document(id: str, safe_mode: bool):
    doc = get_data(db, id)
    if not doc: return False
    try: 
        if not safe_mode:
            path = os.path.abspath(os.path.expanduser(doc["metadatas"][0]["dir"]))
            if os.path.exists(path) :
                os.remove(path)
            else:
                print(f"El archivo no existe: {path}")
        remove_data(database=db, ids=[id])
        return True
    except Exception as e:
        print("Error al borrar el documento del path")
        return False

def update_document(id, metadata, description):
    try:
        return update_data(db, id, metadata, description)
    except Exception as e:
        return False

def get_document(id):
    return get_data(db, id)

