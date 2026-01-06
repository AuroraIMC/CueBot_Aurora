"""
Ejemplo 4: Draft de la interfaz grafica para CueBot
Sin embargo falta la conexion al LLM de tu eleccion :(
"""

import gradio as gr
from PyPDF2 import PdfReader
import requests
import time


# Variable auxiliar para guardar el texto del PDF
CORPUS_TEXT = ''

# Respuestas aleatorias para prueba del chatbot
RESPUESTAS_ALEATORIAS = [
    "Soy la respuesta aleatoria 1...",
    "Soy la respuesta aleatoria 2...",
    CORPUS_TEXT
]

API_URL = "http://127.0.0.1:8000/chat"


def add_text(history, text):
    """
    Agrega texto a la historia del chat y actualiza la
    interfaz
    """

    history = history + [(text, None)]

    return history, gr.update(value="", interactive=False)


def add_file(history, file):
    """
    Permite agrega un texto pdf a la conversacion del chat
    y guardar 
    """
    # agrega el nombre del archivo al Chat
    history = history + [((file.name,), None)]

    # Leemos el texto del archivo PDF y lo guardamos en
    # CORPUS_TEXT para el futuro

    # Abre el archivo PDF en modo lectura binaria
    with open(file.name, 'rb') as pdf_file:
        # Crea un lector de PDF
        pdf_reader = PdfReader(pdf_file)

        # Inicializa una variable para almacenar el texto extraído
        extracted_text = ""

        # Itera sobre todas las páginas del PDF y extrae el texto
        for page_num in range(len(pdf_reader.pages)):
            extracted_text += pdf_reader.pages[page_num].extract_text()

        # Comunica el texto recien leido a la variable global CORPUS_TEXT
        global CORPUS_TEXT
        CORPUS_TEXT = extracted_text
        print(CORPUS_TEXT)
    return history


def bot(history):
    """
    Envía el mensaje del usuario al backend FastAPI
    asegurando texto correcto
    """

    raw_input = history[-1][0]

    # Asegura que sea texto
    if isinstance(raw_input, tuple):
        user_text = raw_input[0]
    else:
        user_text = raw_input

    try:
        payload = {
            "prompt": "Responde en español usando el texto proporcionado.",
            "text": f"{CORPUS_TEXT}\n\nPregunta:\n{user_text}"
        }

        response = requests.post(API_URL, json=payload, timeout=60)
        data = response.json()
        bot_response = data.get("response", "Error: respuesta vacía")

    except Exception as e:
        bot_response = f"Error de conexión: {e}"

    history[-1][1] = ""

    for char in bot_response:
        history[-1][1] += char
        time.sleep(0.03)
        yield history



# Crea la aplicacion de Gradio
with gr.Blocks() as demo:

    # Crea ek chatbot
    chatbot = gr.Chatbot([], elem_id="chatbot", height=750)

    with gr.Row():

        # Cuadro de texto de conversacion
        with gr.Column(scale=0.85):
            txt = gr.Textbox(
                show_label=False,
                placeholder="Especifica el archivo pdf o ingresa un texto",
                container=False
            )

        # Cuadro de subida de archivo
        with gr.Column(scale=0.15, min_width=0):
            btn = gr.UploadButton("📁 Subir Archivo:", file_types=["pdf"])

    # Controlador de acciones para retroalimentar al bot
    # Con su respuesta
    txt_msg = txt.submit(
        fn=add_text,
        inputs=[chatbot, txt],
        outputs=[chatbot, txt],
        queue=False
        ).success(
        fn=bot,
        inputs=chatbot,
        outputs=chatbot
    )

    # Actualiza la convesacion con el texto generado
    txt_msg.success(
        fn=lambda: gr.update(interactive=True),
        inputs=None,
        outputs=[txt],
        queue=False
        )

    # Sube el archivo  y actualiza la conversacion
    file_msg = btn.upload(
        fn=add_file,
        inputs=[chatbot, btn],
        outputs=[chatbot],
        queue=False).success(
        bot, chatbot, chatbot
    )


demo.queue()
if __name__ == "__main__":
    demo.launch(
    share=True
    )