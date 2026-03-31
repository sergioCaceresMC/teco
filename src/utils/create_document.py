import sys
import os
import logging

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

DIR: str = str(os.getenv("DIR"))
logger = logging.getLogger(__name__)

def create_document(name: str, content: str):
    try:
        # Asegurar que el directorio existe
        os.makedirs(DIR, exist_ok=True)
        # Construir la ruta completa del archivo
        file_path = os.path.join(DIR, name)
        # Asegurar que el archivo no existe
        if os.path.exists(file_path):
            raise Exception('Document exist')
        # Escribir el contenido en el archivo
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(content)
        # Verificar que el archivo se creó correctamente
        if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
            logger.info(f"Documento creado exitosamente: {file_path}")
            return file_path
        else:
            logger.warning(f"El archivo se creó pero está vacío o no se pudo verificar: {file_path}")
            return False
    except PermissionError:
        logger.error(f"Permiso denegado para crear el archivo en: {DIR}")
        return False
    except OSError as e:
        logger.error(f"Error de sistema al crear el archivo: {e}")
        return False
    except Exception as e:
        logger.error(f"Error inesperado al crear el documento: {e}")
        return False
