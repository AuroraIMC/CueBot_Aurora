"""
API REST con FastAPI que interactúa con Gemini (LLM).
Permite enviar instrucciones y texto proveniente de archivos
y retorna una respuesta generada por el modelo en español.
"""

import os
import fitz
import requests
from dotenv import find_dotenv, load_dotenv
from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse
from google import genai


# Carga las variables de entorno desde el archivo .env
load_dotenv(find_dotenv())

# Inicializa la aplicación FastAPI
app = FastAPI(
    title="API LLM con Gemini",
)

# Inicializa el cliente de Gemini
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Archivo donde se guarda la conversación
CONVERSATION_FILE = "conversacion_i.txt"


def read_txt(file: UploadFile) -> str:
    """Lee el contenido de un archivo TXT."""
    return file.file.read().decode("utf-8")


def read_pdf(file: UploadFile) -> str:
    """Lee el contenido de un archivo PDF."""
    text = ""
    pdf = fitz.open(stream=file.file.read(), filetype="pdf")

    for page in pdf:
        text += page.get_text()

    return text


def save_conversation(user_prompt: str, text: str, llm_response: str):
    """Guarda la conversación del usuario y la respuesta del LLM."""
    with open(CONVERSATION_FILE, "a", encoding="utf-8") as file:
        file.write(
            "Usuario: "
            + user_prompt
            + ". El texto que deberás analizar es el siguiente: "
            + text
            + "\n"
        )
        file.write("LLM: " + llm_response + "\n\n")


@app.get("/", response_class=HTMLResponse)
async def home():
    """Página principal con el formulario de interacción."""
    return """
    <!DOCTYPE html>
    <html lang="es">
        <head>
            <meta charset="UTF-8">
            <title>Chat con LLM</title>

            <!-- Bootstrap CSS -->
            <link
                href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
                rel="stylesheet"
            >
        </head>
        <body class="bg-light">

            <div class="container mt-5">
                <div class="card shadow">
                    <div class="card-body">
                        <h2 class="card-title mb-4 text-center">
                            Interacción con Gemini
                        </h2>

                        <form
                            action="/generate"
                            method="post"
                            enctype="multipart/form-data"
                        >
                            <div class="mb-3">
                                <label class="form-label">Instrucción</label>
                                <textarea
                                    name="prompt"
                                    class="form-control"
                                    rows="4"
                                    required
                                ></textarea>
                            </div>

                            <div class="mb-3">
                                <label class="form-label">
                                    Archivo (TXT o PDF)
                                </label>
                                <input
                                    type="file"
                                    name="file"
                                    class="form-control"
                                >
                            </div>

                            <div class="d-grid">
                                <button
                                    type="submit"
                                    class="btn btn-primary"
                                >
                                    Enviar
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            </div>

            <!-- Bootstrap JS -->
            <script
                src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"
            ></script>
        </body>
    </html>
    """


@app.post("/generate", response_class=HTMLResponse)
async def generate_response(
    request: Request,
    prompt: str = Form(...),
    file: UploadFile = File(None),
):
    """Genera la respuesta del LLM a partir del prompt y el archivo."""
    text = ""

    if file:
        if file.filename.endswith(".txt"):
            text = read_txt(file)
        elif file.filename.endswith(".pdf"):
            text = read_pdf(file)
        else:
            text = "Formato de archivo no soportado"

    # Prompt final enviado al modelo
    final_prompt = f"""
    Responde siempre en español.

    Instrucción:
    {prompt}

    Texto:
    {text}
    """

    # Llamada al modelo Gemini
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=final_prompt,
    )

    llm_response = response.text

    # Guarda la conversación
    save_conversation(prompt, text, llm_response)

    return f"""
    <!DOCTYPE html>
    <html lang="es">
        <head>
            <meta charset="UTF-8">
            <title>Respuesta del LLM</title>

            <!-- Bootstrap CSS -->
            <link
                href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
                rel="stylesheet"
            >
        </head>
        <body class="bg-light">

            <div class="container mt-5">
                <div class="card shadow">
                    <div class="card-body">
                        <h3 class="card-title mb-3">
                            Respuesta del LLM
                        </h3>

                        <p class="card-text">
                            {llm_response}
                        </p>

                        <a
                            href="/"
                            class="btn btn-secondary mt-3"
                        >
                            Volver
                        </a>
                    </div>
                </div>
            </div>

            <!-- Bootstrap JS -->
            <script
                src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"
            ></script>
        </body>
    </html>
    """


def consumir_api_con_requests():
    """Consume la API usando la librería requests."""
    url = "http://127.0.0.1:8000/generate"

    data = {
        "prompt": "Resume el siguiente texto",
    }

    response = requests.post(url, data=data)

    if response.status_code == 200:
        print("Respuesta de la API:")
        print(response.text)
    else:
        print("Error al consumir la API")
