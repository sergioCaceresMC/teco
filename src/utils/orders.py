import sys
import os
import logging
from openai import OpenAI

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.db_crud import (
    get_database,
    get_data,
    update_data,
    remove_data,
    add_data,
    find_data
)

logger = logging.getLogger(__name__)

MODEL_NAME = os.getenv("EMBEDDING_MODEL", "qwen3-embedding:4b")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")

db = None


class OpenAIEmbeddingFunction:
    def __init__(self):
        self.client = OpenAI(
            base_url=OLLAMA_BASE_URL,
            api_key="ollama"
        )
        self.model = MODEL_NAME

    def __call__(self, texts):
        if isinstance(texts, str):
            texts = [texts]

        response = self.client.embeddings.create(
            model=self.model,
            input=texts
        )

        return [item.embedding for item in response.data]


def init_system():
    global db
    try:
        embeddings = OpenAIEmbeddingFunction()
        db = get_database(embeddings)
    except Exception as e:
        logger.error(e)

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

