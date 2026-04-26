import sys
import os
import logging

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

def read_document(url="."):
    try:
        print(url)
        if not os.path.exists(url):
            raise Exception('Document no exist')
        with open(url, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        return f"Error: el archivo '{url}' no existe."
    except IsADirectoryError:
        return f"Error: '{url}' es un directorio, no un archivo."
    except Exception as e:
        return f"Error al leer el archivo: {e}"