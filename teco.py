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
    get_document,
    create_documents
)
from teco_utils.cache import save_cache, get_cache
from teco_utils.memory import (
    new_memory_direction, 
    get_cache_memory, 
    set_memory,
    where_memory
)
from teco_utils.open_document import open_document
from teco_utils.teco_server import wakeup_teco, sleep_teco

MODE: bool = os.getenv("MODE", "false").lower() == "true"

parser = argparse.ArgumentParser(description='Teco, tu gestor de documentos')
subparsers = parser.add_subparsers(dest='order', help='Comandos disponibles')

# ============= Wakeup
parser_wakeup = subparsers.add_parser('wakeup', help='Up server')

# ============= Sleep
parser_sleep = subparsers.add_parser('sleep', help='Down server')

# ============= Eat
parser_eat = subparsers.add_parser('eat', help='Create a new document')
parser_eat.add_argument('dir', help='Title of document')

# ============= New
parser_new = subparsers.add_parser('new', help='Create a new document')
parser_new.add_argument('title', help='Title of document')
parser_new.add_argument('-dir', nargs='?', default="", type=str, help='Path of document')
parser_new.add_argument('-topics', nargs='?', type=str, help='Topics')
parser_new.add_argument('-name', nargs='?', type=str, help='Name of document')
parser_new.add_argument('-execution', nargs='?', type=str, help='Methods of execution')
parser_new.add_argument('-abstract', nargs='?', type=str, help='Description of document')

# ============= Find
parser_find = subparsers.add_parser('find', help='Find documents')
parser_find.add_argument('query', help='Query')
parser_find.add_argument('-k', nargs='?', type=str, help='Number of documents to list')

# ============= Update
parser_update = subparsers.add_parser('update', help='Update document')
parser_update.add_argument('id', help='ID')
parser_update.add_argument('-title', nargs='?', type=str, help='Title')
parser_update.add_argument('-topics', nargs='?', type=str, help='Topics')
parser_update.add_argument('-execution', nargs='?', type=str, help='Methods of execution')
parser_update.add_argument('-abstract', nargs='?', type=str, help='Description of document')

# ============= Execution
parser_execution = subparsers.add_parser('execute', aliases=['exec'], help='Update document')
parser_execution.add_argument('id', nargs='?', help='ID')
parser_execution.add_argument('-d', nargs='?', help='Document position')
parser_execution.add_argument('-args', default="",nargs='?', help='ID')

# ============= Memory
parser_memo = subparsers.add_parser('memory', aliases=['memo'], help='Memory commands')
memo_sub = parser_memo.add_subparsers(dest="memo_order")

# ===== show
parser_show = memo_sub.add_parser("show", help="Show actual memory")
parser_show = memo_sub.add_parser("all", help="Show all memories")

# ===== set
parser_set = memo_sub.add_parser("set", help="Set memory")
parser_set.add_argument("name", help="Name of memory")

# ===== new 
parser_new = memo_sub.add_parser("new", help="Create memory")
parser_new.add_argument("name", help="Name of memory")
parser_new.add_argument("direction", help="Direction of memory")
# ============= End Memory

# ============= Delete
parser_delete = subparsers.add_parser('delete', aliases=['del'], help='Delete document')
parser_delete.add_argument('id', help='ID')
parser_delete.add_argument('-safe', nargs='?', default=MODE, help='Document position')

# ============= Open
parser_open = subparsers.add_parser('open', aliases=['o'], help='Open document')
parser_open.add_argument('id', nargs='?', help='ID')
parser_open.add_argument('-d', nargs='?', help='Document position')

# ============= Show
parser_show = subparsers.add_parser('show', aliases=['show'], help="Show document's info")
parser_show.add_argument('id', nargs='?', help='ID')
parser_show.add_argument('-d', nargs='?', help='Document position')

args = parser.parse_args()

def update():
    doc = get_document(args.id)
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

def find():
    docs = find_document(args.query, args.k)    
    if not docs: return
    save_cache(docs)
    for doc in docs:
        try:
            print(doc["id"], "|", doc["metadata"]["title"])
        except Exception as e:
            pass

def open():
    if args.d:
        doc = get_cache()[int(args.d)-1]
        if not doc: 
            print("Document not found")
            return
        open_document(doc["metadata"]["dir"], mode=1)
    
    else:
        doc = get_document(args.id)
        if not doc: return
        open_document(doc["metadatas"][0]["dir"], mode=1)
        
def show():
    if args.d:
        doc = get_cache()
        if args.d != "all":
            print(json.dumps(doc[int(args.d)-1], indent=4))
        else:
            print(json.dumps(doc, indent=4))
        
    else:
        doc = get_document(args.id)
        if not doc: 
            print("Document not found")
            return
        print(json.dumps(
            {
                "id": args.id, 
                "document": doc["documents"][0], 
                "metadata": doc["metadatas"][0]
            }, indent=4)
        )

def execution():
    if args.d:
        dl = [(int(d.strip())-1) for d in args.d.lower().split(",")]
        print(dl)
        argsl = [arg.strip().split(",") for arg in args.args.split()]
        print(args)
        cache = get_cache()
        for i in range(len(dl)):
            doc = cache[dl[i]]
            command: list = ['wt', doc["metadata"]["execution"], doc["metadata"]["dir"]]
            try:
                command.extend(argsl[i])
            except Exception as e:
                pass
            print(command)
            subprocess.run(
                command, 
                shell=False, 
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
            )
    
    else:
        doc = get_document(args.id)
        if not doc: 
            print("Document not found")
            return
        command = ['wt', doc["metadatas"][0]["execution"], doc["metadatas"][0]["dir"]]
        arg: str = args.args
        command.append(arg.strip().split())
        subprocess.run([
            'wt', doc["metadatas"][0]["execution"], doc["metadatas"][0]["dir"]
        ], shell=False, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        
def delete():
    if delete_document(args.id, args.safe):
        print("Archivo eliminado con éxito")
        return
    print("Error al eliminar el archivo")

def memory():
    command = args.memo_order

    if command == "all":
        for memo in get_cache_memory():
            print(f"{memo['name']} | {memo['direction']}")

    elif command == "set":
        memos = get_cache_memory()
        memo = next((m for m in memos if m["name"] == args.name), None)

        if not memo:
            print("No se encontró la memoria")
            return
        set_memory(memo["direction"])

    elif command == "new":
        new_memory_direction(args.direction, args.name)
    
    elif command == None or command == "show":
        memos = get_cache_memory()
        memo = next(
            (m for m in memos if m["direction"] == where_memory()),
            {'name': None, 'direction': None}
        )
        print(f"{memo['name']} | {memo['direction']}")

def main():

    if args.order == "wakeup":
        wakeup_teco()
    
    elif args.order == "sleep":
        sleep_teco()
    
    elif args.order == "memory" or args.order == "memo":
        memory()

    elif args.order == "update":
        update()

    elif args.order == "find":
        find()
        
    elif args.order == "open" or args.order == "o":
        open()
    
    elif args.order == "show":
        show()
    
    elif args.order == "delete" or args.order == "del":
        delete()

    elif args.order == "execution" or args.order == "exec":
        execution()
    
    elif args.order == "eat":
        create_documents(args.dir)

    elif args.order == "new":
        create_document(args.title, args.name, args.topics, args.execution, args.abstract, args.dir)

if __name__=="__main__": 
    main()

        