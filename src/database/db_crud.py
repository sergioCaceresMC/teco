import os 
import shutil
import logging
from uuid import uuid4
from langchain_chroma import Chroma
from langchain_core.documents import Document

DIR: str = os.getenv("DIR", "")
CHROMA: str = os.getenv("CHROMA_PATH", "chromadb")
CHROMA_PATH = os.path.abspath(os.path.join(DIR, CHROMA))

logger = logging.getLogger(__name__)

def reset_data(embedding_model) -> Chroma:
    # Limpiar directorio si existe
    if os.path.exists(CHROMA_PATH):
        try:
            shutil.rmtree(CHROMA_PATH)
        except Exception as e:
            logger.error(e)
    
    # Crear un documento dummy para inicializar la base
    dummy_doc = Document(
        page_content="This is my first memory",
        metadata={
            "title": "My first memory", 
            "name": "", 
            "dir": ".",
            "abstract": "My first memory", 
            "execution": "", 
            "topics": ["init", "system"]
        }
    )
    
    # Crear la base con un documento dummy
    db = Chroma.from_documents(
        documents=[dummy_doc],
        collection_name="Teco-memory",
        persist_directory=CHROMA_PATH,
        embedding=embedding_model
    )
    print(f"Ok, i'm ready to help you to save documents")
    return db

def get_database(embedding_model):
    p = os.path.join(CHROMA_PATH, "chroma.sqlite3")
    print(p)
    if os.path.exists(p) and os.path.isdir(CHROMA_PATH):
        # Verificar si la base de datos tiene contenido
        try:
            db = Chroma(
                collection_name="Teco-memory",
                embedding_function=embedding_model,
                persist_directory=CHROMA_PATH
            )
            return db
            
        except Exception as e:
            logger.error(e)
            return reset_data(embedding_model)
    else:
        print(f"Wait! I have no memory yet...")
        return reset_data(embedding_model)

def find_data(database, query, k):
    results = database.similarity_search_with_score(query, k)
    return results

def add_data(
        database, 
        content="A module to validate the input of a script in Python", 
        metadata={"dir": "./utils/validate.py"}):
    try:
        documents = [
            Document(
                page_content= content,
                metadata=metadata,
            )
        ]
        uuids = [str(uuid4()) for _ in range(len(documents))]
        database.add_documents(documents=documents, ids=uuids)
        logger.info(f"{len(documents)} documents were added")
        return True
    except Exception as e:
        print("Error in database:", e)
        return False

def update_data(database, id, new_metadata, new_content):
    try:
        database.update_documents(
            ids=[id],
            documents=[Document(
                page_content= new_metadata,
                metadata= new_content,
            )]
        )
        return True
    except Exception as e:
        print(e)
        return False

def remove_data(database, ids):
    try:
        database.delete(ids)
    except Exception as e:
        raise Exception("Error al eliminar el elemento")

def get_data(database, id):
    try:
        resultado = database.get(
            ids=[id],
            include=["documents", "metadatas"]
        )
        return resultado
    except Exception as e:
        return False