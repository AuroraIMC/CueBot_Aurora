"""
API REST con FastAPI que conecta un chatbot con un LLM (Gemini).
Recibe instrucciones y texto, y retorna una respuesta en español.
"""

import os
from dotenv import load_dotenv, find_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from google import genai

load_dotenv(find_dotenv())

# Inicializa FastAPI
app = FastAPI(
    title="CueBot LLM API",
    description="Chatbot conectado a un LLM usando FastAPI",
    version="1.0",
)

# Inicializa cliente Gemini
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def sanitize_text(text: str) -> str:
    """
    Limpia el texto para evitar errores de JSON.
    """
    text = text.replace('"', '\\"')
    text = text.replace('\n', '\\n')
    return text


class ChatRequest(BaseModel):
    prompt: str
    text: str


@app.post("/chat")
def chat(request: ChatRequest):
    """
    Endpoint principal del chatbot.
    """
    clean_text = sanitize_text(request.text)

    full_prompt = f"""
    Instrucción:
    {request.prompt}

    Texto:
    {clean_text}
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=full_prompt
    )

    return {
        "response": response.text
    }