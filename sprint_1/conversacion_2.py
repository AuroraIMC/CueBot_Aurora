"""
Script que utiliza Gemini para:
1. Leer un archivo PDF.
2. Extraer 5 viñetas importantes del contenido.
3. Guardar toda la conversación en un archivo TXT.

"""

from google import genai
from dotenv import load_dotenv, find_dotenv
import os
import fitz  # Librería para lectura de PDF


load_dotenv(find_dotenv())
API_KEY = os.getenv("GEMINI_API_KEY")

# Cliente de Gemini
client = genai.Client(api_key=API_KEY)

LOG_FILE = "conversacion_2.txt"


def guardar(linea):
    with open(LOG_FILE, "a", encoding="utf-8") as archivo:
        archivo.write(linea + "\n")


def extraer_texto_pdf(ruta_pdf):
    documento = fitz.open(ruta_pdf)
    texto = ""

    for pagina in documento:
        texto += pagina.get_text()

    documento.close()
    return texto


# Procesamiento del PDF

texto_pdf = extraer_texto_pdf("cuento.pdf")

prompt_vinetas = (
    "Extrae exactamente 5 viñetas que representen los elementos más "
    "importantes de la siguiente historia completa:\n\n"
    f"{texto_pdf}"
)

respuesta_vinetas = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt_vinetas
)

vinetas = respuesta_vinetas.text

print("\n=== 5 viñetas del cuento ===")
print(vinetas)

guardar("=== Viñetas generadas ===")
guardar(vinetas)
guardar("\n=== Fin de conversación inciso 2 ===\n")
