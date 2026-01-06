"""
Ejemplo 4: Draft de la interfaz grafica para CueBot
Conectado a un LLM mediante una API FastAPI
"""

import gradio as gr
from PyPDF2 import PdfReader
import time
import requests

API_URL = "http://localhost:8000/chat"

CORPUS_TEXT = ""


def add_text(history, text):
    history.append(
        {"role": "user", "content": text}
    )
    return history, gr.update(value="", interactive=False)


def add_file(history, file):
    history.append(
        {"role": "user", "content": f"📄 Archivo cargado: {file.name}"}
    )

    pdf_reader = PdfReader(file.name)
    extracted_text = ""

    for page in pdf_reader.pages:
        extracted_text += page.extract_text()

    global CORPUS_TEXT
    CORPUS_TEXT = extracted_text

    return history


def bot(history):
    user_question = history[-1]["content"]

    if CORPUS_TEXT.strip() == "":
        response_text = "⚠️ Primero debes subir un archivo PDF."
    else:
        payload = {
            "prompt": user_question,
            "text": CORPUS_TEXT
        }

        try:
            api_response = requests.post(API_URL, json=payload, timeout=30)
            response_text = api_response.json().get(
                "response",
                "No se obtuvo respuesta del LLM."
            )
        except Exception:
            response_text = "❌ Error al comunicarse con el API."

    history.append(
        {"role": "assistant", "content": ""}
    )

    for char in response_text:
        history[-1]["content"] += char
        time.sleep(0.04)
        yield history


with gr.Blocks() as demo:

    chatbot = gr.Chatbot(
    [],
    height=750,
    type="messages"   # 👈 ESTA ES LA CLAVE
    )


    with gr.Row():
        with gr.Column(scale=0.85):
            txt = gr.Textbox(
                show_label=False,
                placeholder="Escribe una pregunta sobre el PDF",
            )

        with gr.Column(scale=0.15):
            btn = gr.File(
                label="📁 Subir PDF",
                file_types=[".pdf"]
            )

    txt.submit(
        fn=add_text,
        inputs=[chatbot, txt],
        outputs=[chatbot, txt],
        queue=False
    ).success(
        fn=bot,
        inputs=chatbot,
        outputs=chatbot
    ).success(
        fn=lambda: gr.update(interactive=True),
        inputs=None,
        outputs=[txt],
        queue=False
    )

    btn.change(
        fn=add_file,
        inputs=[chatbot, btn],
        outputs=[chatbot],
        queue=False
    )


demo.queue()

if __name__ == "__main__":
    demo.launch(share=True)
