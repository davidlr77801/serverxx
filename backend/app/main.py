from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import mariadb
import os
import hashlib
import requests
from dotenv import load_dotenv

load_dotenv()  # Cargar variables de entorno

app = FastAPI()

# Permitir solicitudes desde el frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción cambia esto a tu dominio específico
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Conexión a la base de datos MariaDB
try:
    db = mariadb.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )
    cursor = db.cursor()
    print("✅ Conectado a la base de datos MariaDB")
except mariadb.Error as e:
    print(f"❌ Error al conectar a la base de datos: {e}")

# Configurar rutas estáticas y templates
app.mount("/static", StaticFiles(directory="backend/static"), name="static")
templates = Jinja2Templates(directory="frontend")

# Ruta principal (carga el formulario HTML)
@app.get("/", response_class=HTMLResponse)
def root(request: Request):
    return templates.TemplateResponse("formulario3.html", {"request": request})

# Ruta para registrar usuario (usa /registro ahora)
@app.post("/registro")
def registrar(email: str = Form(...), password: str = Form(...)):
    if not email or not password:
        return JSONResponse(content={"message": "Campos vacíos"}, status_code=400)

    password_hash = hashlib.sha256(password.encode()).hexdigest()

    cursor.execute("SELECT * FROM cuentas WHERE email = %s", (email,))
    if cursor.fetchone():
        return JSONResponse(content={"message": "Este correo ya está registrado"}, status_code=400)

    cursor.execute("INSERT INTO cuentas (email, password) VALUES (%s, %s)", (email, password_hash))
    db.commit()

    return JSONResponse(content={"message": "Usuario registrado correctamente"})

# Ruta para buscar Pokémon
@app.post("/buscar_pokemon")
def buscar_pokemon(nombre: str = Form(...)):
    url = f"https://pokeapi.co/api/v2/pokemon/{nombre.lower()}"
    response = requests.get(url)

    if response.status_code != 200:
        return JSONResponse(content={"message": "Pokémon no encontrado"}, status_code=404)

    data = response.json()
    resultado = {
        "nombre": data["name"],
        "peso": data["weight"],
        "imagen": data["sprites"]["front_default"],
        "tipos": [tipo["type"]["name"] for tipo in data["types"]]
    }

    return JSONResponse(content=resultado)
