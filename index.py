import sys
import os
from dotenv import load_dotenv

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "./src")))

from app import app
from utils.orders import init_system
from database.db_crud import reset_data

load_dotenv()

PORT: int = int(os.getenv("PORT", 5000))

# Para evitar una doble carga del modelo mientras estoy debugeando
if os.environ.get("WERKZEUG_RUN_MAIN") == "true":
    init_system()

if __name__=="__main__":
    app.run(port=PORT, debug=False)