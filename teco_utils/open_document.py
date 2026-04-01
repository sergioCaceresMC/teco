import subprocess
import sys 
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

EDITOR_PATH: str = str(os.getenv("EDITOR_PATH"))
EDITOR_MODE: str = str(os.getenv("EDITOR_MODE"))

def open_document(path_dir, name="", mode = 1):
    
    if name != "":
        ruta_completa = os.path.join(path_dir, name)
    else:
        ruta_completa = os.path.join(path_dir)

    if not os.path.exists(ruta_completa):
        # Modificación o creación con sobreescritura
        if mode == 0: # find or create
            create_empty_document(ruta_completa)
        # Solo lectura sin creación
        elif mode == 1: # find
            print("El documento no existe en la ruta guardada")
            return False
    else:
        # Creación sin sobreescritura
        if mode == 2: # create
            create_empty_document(ruta_completa)
        else: 
            if mode != 1: # find
                print("El documento ya existe en la ruta")
    
    if EDITOR_MODE != "app":
        subprocess.Popen([
            'wt', EDITOR_MODE, ruta_completa
        ], shell=False, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    else:        
        subprocess.Popen([
            'wt', EDITOR_PATH, ruta_completa
        ], shell=False)
    
    return ruta_completa

def create_empty_document(path_dir):
    try:
        with open(path_dir, 'w', encoding='utf-8') as file:
            file.write("# Write here your code")
        return path_dir
    except Exception as e:
        print(e)
        return False