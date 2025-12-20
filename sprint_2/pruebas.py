"""
API REST con FastAPI que interactúa con Gemini (LLM).
Permite enviar instrucciones y texto proveniente de archivos
y retorna una respuesta generada por el modelo en español.
"""

from fastapi import FastAPI, UploadFile, File, Form, Request
from fastapi.responses import HTMLResponse
from google import genai
from dotenv import load_dotenv, find_dotenv
import fitz
import os
import requests  # Librería requests para consumir la API

load_dotenv(find_dotenv())

app = FastAPI(
    title="API LLM con Gemini",
)

# Inicializa el cliente de Gemini
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Archivo de conversación
CONVERSATION_FILE = "conversacion_2.txt"


def read_txt(file: UploadFile) -> str:
    """
    Lee un archivo TXT.
    """
    return file.file.read().decode("utf-8")


def read_pdf(file: UploadFile) -> str:
    """
    Lee un archivo PDF y extrae su texto.
    """
    text = ""
    pdf = fitz.open(stream=file.file.read(), filetype="pdf")

    for page in pdf:
        text += page.get_text()

    return text


def save_conversation(user_prompt: str, text: str, llm_response: str):
    """
    Guarda la conversación en un archivo TXT
    con el formato solicitado.
    """
    with open(CONVERSATION_FILE, "a", encoding="utf-8") as file:
        file.write(
            "Usuario: " + user_prompt +
            ". El texto que deberás analizar es el siguiente: " +
            text + "\n"
        )
        file.write("LLM: " + llm_response + "\n\n")


@app.get("/", response_class=HTMLResponse)
async def home():
    """
    Página web para interactuar con el usuario.
    """
    return """
    <html>
        <head>
            <title>Chat con LLM</title>
        </head>
        <body>
            <h2>Interacción con Gemini</h2>
            <form action="/generate" method="post" enctype="multipart/form-data">
                <label>Instrucción:</label><br>
                <textarea name="prompt" rows="4" cols="60" required></textarea><br><br>

                <label>Archivo (TXT o PDF):</label><br>
                <input type="file" name="file"><br><br>

                <button type="submit">Enviar</button>
            </form>
        </body>
    </html>
    """


@app.post("/generate", response_class=HTMLResponse)
async def generate_response(
    request: Request,
    prompt: str = Form(...),
    file: UploadFile = File(None)
):
    """
    Procesa la instrucción, envía el contenido al LLM
    y guarda la conversación en un archivo TXT.
    """

    text = ""

    if file:
        if file.filename.endswith(".txt"):
            text = read_txt(file)
        elif file.filename.endswith(".pdf"):
            text = read_pdf(file)
        else:
            text = "Formato de archivo no soportado"

    # Prompt final
    final_prompt = f"""
    Responde siempre en español.

    Instrucción:
    {prompt}

    Texto:
    {text}
    """

    # Llamada a Gemini
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=final_prompt
    )

    llm_response = response.text

    # Guarda la conversación
    save_conversation(prompt, text, llm_response)

    return f"""
    <html>
        <body>
            <h3>Respuesta del LLM</h3>
            <p>{llm_response}</p>
            <br>
            <a href="/">Volver</a>
        </body>
    </html>
    """


def consumir_api_con_requests():
    """
    Cliente que consume la API usando la librería requests.
    Este método simula una petición externa a la API.
    """

    url = "http://127.0.0.1:8000/generate"

    data = {
        "prompt": "Resume el siguiente texto"
    }

    response = requests.post(url, data=data)

    if response.status_code == 200:
        print("Respuesta de la API:")
        print(response.text)
    else:
        print("Error al consumir la API")
