"""
Script que utiliza Gemini para:
1. Generar un resumen en español de dos párrafos.
2. Leer el archivo news_digital_bank.txt.
3. Incluir un tercer párrafo con el diario de origen y el título de la noticia.
4. Mostrar la respuesta generada por el modelo.
"""

import os
from dotenv import load_dotenv, find_dotenv
from google import genai


def main():
    load_dotenv(find_dotenv())
    api_key = os.getenv("GEMINI_API_KEY")

    client = genai.Client(api_key=api_key)

    # Lectura del archivo fuente
    with open("news_digital_bank.txt", "r", encoding="utf-8") as file:
        contenido = file.read()

    # Prompt enviado al modelo
    prompt = (
        "Genera un resumen en español de dos párrafos del siguiente texto.\n"
        "Incluye un tercer párrafo indicando el diario de origen "
        "y el título de la noticia.\n\n"
        f'TEXTO:\n"""{contenido}"""'
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    print(response.text)


if __name__ == "__main__":
    main()
