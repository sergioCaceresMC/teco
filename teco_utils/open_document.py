import subprocess
import sys 
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

EDITOR_PATH: str = str(os.getenv("EDITOR_PATH"))
EDITOR_MODE: str = str(os.getenv("EDITOR_MODE"))

def open_document(path_dir, name="", mode=1):

    if name != "":
        ruta_completa = os.path.join(path_dir, name)
    else:
        ruta_completa = path_dir

    exists = os.path.exists(ruta_completa)

    # MODE 2: crear o sobrescribir
    if mode == 2:
        create_empty_document(ruta_completa)

    # MODE 1: abrir solo si existe
    elif mode == 1:
        if not exists:
            print("El documento no existe en la ruta guardada")
            return False

    # MODE 0: crear si no existe, abrir si existe
    elif mode == 0:
        if not exists:
            create_empty_document(ruta_completa)

    else:
        print("Modo inválido")
        return False

    # Abrir documento
    if EDITOR_MODE != "app":
        subprocess.Popen(
            ['wt', EDITOR_MODE, ruta_completa],
            shell=False,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
        )
    else:
        subprocess.Popen(
            ['wt', EDITOR_PATH, ruta_completa],
            shell=False
        )

    return ruta_completa

def create_empty_document(path, overwrite=True):
    try:
        if not overwrite and os.path.exists(path):
            return path
        with open(path, 'w', encoding='utf-8') as file:
            file.write("# Write here your code")
        return path
    except Exception as e:
        print(f"Error creating document: {e}")
        return False