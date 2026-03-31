import sys
import os
import requests

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

PORT: int = int(os.getenv("PORT", 5000))

def send_json(url: str = "/terminal/find", message: dict = {"search": "hello world"}):
    try:
        r = requests.post(
            url=f"http://127.0.0.1:{PORT}{url}", 
            json=message
        )
        return r.json()
    except Exception as e:
        raise Exception("Ha ocurrido un error en la comunicación con Teco-server")