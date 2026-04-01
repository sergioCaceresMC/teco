import sys
import os
import argparse
import subprocess
import json
from dotenv import load_dotenv

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), ".")))

load_dotenv()
from teco_utils.crud_documents import (
    create_document,
    find_document,
    update_metadata_document,
    delete_document,
    _get_document
)
from teco_utils.cache import save_cache, get_cache
from teco_utils.open_document import open_document
from teco_utils.teco_server import wakeup_teco, sleep_teco

parser = argparse.ArgumentParser(description='Teco, tu gestor de documentos')
subparsers = parser.add_subparsers(dest='order', help='Comandos disponibles')

# Wakeup
parser_wakeup = subparsers.add_parser('wakeup', help='Up server')

# Wakeup
parser_sleep = subparsers.add_parser('sleep', help='Down server')

# New
parser_new = subparsers.add_parser('new', help='Create a new document')
parser_new.add_argument('title', help='Title of document')
parser_new.add_argument('--topics', nargs='?', type=str, help='Topics')
parser_new.add_argument('--name', nargs='?', type=str, help='Name of document')
parser_new.add_argument('--execution', nargs='?', type=str, help='Methods of execution')
parser_new.add_argument('--abstract', nargs='?', type=str, help='Description of document')

# Find
parser_find = subparsers.add_parser('find', help='Find documents')
parser_find.add_argument('query', help='Query')
parser_find.add_argument('--k', nargs='?', type=str, help='Number of documents to list')

# Update
parser_update = subparsers.add_parser('update', help='Update document')
parser_update.add_argument('id', help='ID')
parser_update.add_argument('--title', nargs='?', type=str, help='Title')
parser_update.add_argument('--topics', nargs='?', type=str, help='Topics')
parser_update.add_argument('--execution', nargs='?', type=str, help='Methods of execution')
parser_update.add_argument('--abstract', nargs='?', type=str, help='Description of document')

# Execution
parser_execution = subparsers.add_parser('execute', aliases=['exec'], help='Update document')
parser_execution.add_argument('id', nargs='?', help='ID')
parser_execution.add_argument('-n', nargs='?', help='ID')

# Delete
parser_delete = subparsers.add_parser('delete', aliases=['del'], help='Delete document')
parser_delete.add_argument('id', help='ID')

# Open
parser_open = subparsers.add_parser('open', aliases=['o'], help='Open document')
parser_open.add_argument('id', nargs='?', help='ID')
parser_open.add_argument('-n', nargs='?', help='ID')

# Show
parser_show = subparsers.add_parser('show', aliases=['show'], help="Show document's info")
parser_show.add_argument('id', nargs='?', help='ID')
parser_show.add_argument('-n', nargs='?', help='ID')

args = parser.parse_args()

def main():

    if args.order == "wakeup":
        wakeup_teco()
        print("Teco has woken up")
    
    elif args.order == "sleep":
        sleep_teco()
        print("Teco goes to sleep")

    elif args.order == "update":
        doc = _get_document(args.id)
        if not doc: return
        try:
            update_metadata_document(
                id= args.id,
                title = args.title, 
                topics= args.topics, 
                code= args.execution, 
                abstract= args.abstract,  
                old_metadata = doc["metadatas"][0]
            )
            print("Archivo actualizado con éxito")
        except Exception as e:
            print("Ha ocurrido un error al actualizar los metadatos:\n", e)

    elif args.order == "find":
        docs = find_document(args.query, args.k)    
        if not docs: return
        save_cache(docs)
        for doc in docs:
            try:
                print(doc["id"], "|", doc["metadata"]["title"])
            except Exception as e:
                pass
        
    elif args.order == "open" or args.order == "o":
        if args.n:
            try:
                doc = get_cache()[int(args.n)]
                #print(doc)
                open_document(doc["metadata"]["dir"], mode=1)
            except Exception as e:
                print("Error in arg")
                doc = False
        else:
            doc = _get_document(args.id)
            if not doc: return
            try:
                #print("dir:",doc["metadatas"][0]["dir"])
                open_document(doc["metadatas"][0]["dir"], mode=1)
            except Exception as e:
                print(e)
    
    elif args.order == "show":
        if args.n:
            try:
                doc = get_cache()[int(args.n)]
                print(json.dumps(doc, indent=4)) 
            except Exception as e:
                print("Error in arg")
                doc = False
        else:
            doc = _get_document(args.id)
            if not doc: return
            try:
                print(json.dumps(doc["metadatas"][0], indent=4)) 
            except Exception as e:
                print(e)
    
    elif args.order == "delete" or args.order == "del":
        try:
            if delete_document(args.id):
                print("Archivo eliminado con éxito")
                return
        except Exception as e:
            pass
        print("Error al eliminar el archivo")

    elif args.order == "execution" or args.order == "exec":
        if args.n:
            try:
                nl = [int(n.strip()) for n in args.n.lower().split(",")]
                for n in nl:
                    doc = get_cache()[n]
                    subprocess.run([
                        'wt', doc["metadata"]["execution"], doc["metadata"]["dir"]
                    ], shell=False, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
            except Exception as e:
                print("Error in arg")
                doc = False
        else:
            doc = _get_document(args.id)
            if not doc: return
            try:
                subprocess.run([
                    'wt', doc["metadatas"][0]["execution"], doc["metadatas"][0]["dir"]
                ], shell=False, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
            except Exception as e:
                pass
    
    elif args.order == "new":
        create_document(args.title, args.name, args.topics, args.execution, args.abstract)

if __name__=="__main__": 
    main()