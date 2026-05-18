from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv

import requests
import os
import sys
import threading
import webbrowser
import time
import uvicorn
import socket

# --- 1. RESOLVEDOR DE RUTAS PARA PYINSTALLER ---
# Movemos esta función hacia arriba para usarla inmediatamente
def obtener_ruta_recursos():
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        return sys._MEIPASS
    return os.path.abspath(os.path.dirname(__file__))

RUTA_BASE = obtener_ruta_recursos()

# --- 2. CARGAR VARIABLES DE ENTORNO SEGURAS ---
# Le decimos a dotenv exactamente dónde está el archivo oculto en el .exe
ruta_env = os.path.join(RUTA_BASE, ".env")
load_dotenv(dotenv_path=ruta_env)

app = FastAPI(title="Proxy InConcert API Multi-Marca")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Diccionario centralizado de configuración por marca
INTERACTIONS_CONFIG = {
    "uvm": {
        "digital": {
            "base_url": os.getenv("URL_UVM_DIGITALES"),
            "token": os.getenv("TOKEN_DIGITAL_UVM")
        },
        "dialer": {
            "base_url": os.getenv("URL_UVM_DIALER"),
            "token": os.getenv("TOKEN_DIALER_UVM")
        }
    },
    "unitec": {
        "digital": {
            "base_url": os.getenv("URL_UNITEC_DIGITALES"),
            "token": os.getenv("TOKEN_DIGITAL_UNITEC")
        },
        "dialer": {
            "base_url": os.getenv("URL_UNITEC_DIALER"),
            "token": os.getenv("TOKEN_DIALER_UNITEC")
        }
    }
}

@app.get("/api/interacciones/{brand}/{environment}/{interaction_id:path}")
def get_interaction(brand: str, environment: str, interaction_id: str):
    
    # 1. Validar que la marca exista en el diccionario
    raw_brand = brand.lower()
    raw_env = environment.lower()
    
    if raw_brand not in INTERACTIONS_CONFIG:
        raise HTTPException(status_code=400, detail=f"Marca '{brand}' no soportada. Usa 'uvm' o 'unitec'.")
    
    if raw_env not in INTERACTIONS_CONFIG[raw_brand]:
        raise HTTPException(status_code=400, detail=f"Ambiente '{environment}' no soportado para la marca {brand}.")
    
    config = INTERACTIONS_CONFIG[raw_brand][raw_env]
    
    # 2. Validar que tengamos los datos en el .env
    if not config["token"] or not config["base_url"]:
        raise HTTPException(status_code=500, detail=f"Falta configuración en el servidor para la marca {raw_brand}.")
    
    headers = {
        "Authorization": f"Bearer {config['token']}",
        "Accept-Encoding": "gzip"
    }
    
    clean_base_url = config['base_url'].rstrip('/')
    
    # Construir la URL final
    url_path = f"{clean_base_url}/{interaction_id}"
    
    print(f"Enviando URL cruda a InConcert: {url_path}")
    
    try:
        # Hacer request
        response = requests.get(url_path, headers=headers)
        
        # Manejo de excepciones (ej. 401, 404)
        response.raise_for_status()
        
        # Devolvemos el JSON limpio al front
        return response.json()
    except requests.exceptions.RequestException as error:
        # Manejor de errores si la peticion falla
        status_code = response.status_code if 'response' in locals() and response else 500
        error_body = response.text if 'response' in locals() and response else str(error)
        raise HTTPException(status_code=status_code, detail=f"InConcert dice: {error_body}")

def obtener_ruta_recursos():
    """Detecta la ruta base real dependiendo de si es un .exe o el script normal"""
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        # Si se ejecuta como .exe, busca en la carpeta temporal secreta de Windows
        return sys._MEIPASS
    
    # Si se ejecuta como script normal, usa la carpeta actual
    return os.path.abspath(os.path.dirname(__file__))

# Calculamos las rutas absolutas seguras
RUTA_BASE = obtener_ruta_recursos()

# CAMBIO AQUÍ: Ahora busca la carpeta "frontend_build"
RUTA_BUILD = os.path.join(RUTA_BASE, "frontend_build") 

RUTA_APP = os.path.join(RUTA_BUILD, "_app")
RUTA_INDEX = os.path.join(RUTA_BUILD, "index.html")

# Calculamos las rutas absolutas seguras
RUTA_BASE = obtener_ruta_recursos()
RUTA_BUILD = os.path.join(RUTA_BASE, "frontend_build") 
RUTA_APP = os.path.join(RUTA_BUILD, "_app")
RUTA_INDEX = os.path.join(RUTA_BUILD, "index.html")

# --- 2. SERVIR EL FRONTEND (CONDICIONAL) ---
# Solo intentamos montar Svelte si la carpeta realmente existe
if os.path.exists(RUTA_APP):
    app.mount("/_app", StaticFiles(directory=RUTA_APP), name="_app")

@app.get("/")
def serve_frontend():
    if os.path.exists(RUTA_INDEX):
        return FileResponse(RUTA_INDEX)
    return {"mensaje": "Backend en modo desarrollo 🚀. Abre tu terminal de Svelte (localhost:5173) para ver la interfaz."}

# --- 3. AUTO-ARRANQUE PARA EL EJECUTABLE (CONDICIONAL) ---
def open_browser():
    time.sleep(1.5)
    webbrowser.open("http://127.0.0.1:8000")

def is_port_in_use(port):
    """Revisa si el puerto ya está siendo usado por otro proceso"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('127.0.0.1', port)) == 0

if __name__ == "__main__":
    puerto = 8000
    
    # 1. Si el puerto ya está ocupado, solo abrimos el navegador y matamos este segundo intento silenciosamente
    if is_port_in_use(puerto):
        print(f"El servidor ya está corriendo en el puerto {puerto}. Abriendo pestaña...")
        webbrowser.open(f"http://127.0.0.1:{puerto}")
        sys.exit(0)
        
    # 2. Si el puerto está libre, arrancamos el servidor normalmente
    if getattr(sys, 'frozen', False):
        threading.Thread(target=open_browser).start()
    
    uvicorn.run(app, host="127.0.0.1", port=8000)