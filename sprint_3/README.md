# Sprint 2 — CueBot_Aurora

# Resumen
En este sprint se realizó un código que utiliza FastAPI para interactuar con el modelo LLM elegido de Gemini, 
se le envía una instrucción en este caso se usa el ejemplo de "dame un resumen en 5 viñetas", y se sube un archivo .txt


# Requisitos
- Python 3.8+
- Windows (instrucciones de activación incluidas)
- FastAPI
- gradio
- Clave de Gemini en el archivo raíz `.env`:
  GEMINI_API_KEY=tu_api_key_aqui
- Actualizar requirements al los que estan en el sprint 3 como se indica más adelante.

# Instalación
1. Crear y activar entorno virtual (PowerShell):
   ```ps1
   python -m venv env
   .\env\Scripts\Activate.ps1
   pip install -r sprint_3/requirements.txt
   ```
   En CMD:
   ```cmd
   .\env\Scripts\activate
   pip install -r sprint_3/requirements.txt
   ```


# Uso
Ejecutar api_cuebot_llm.py
```ps1
uvicorn api_cuebot_llm:app --reload
```
Ejecutar cuebot_llm.py
```ps2 
python cuebot_llm.py
```

ingresar a los enlaces 
enlace de fastapi
http://127.0.0.1:8000/ 
enlace de interacion con gradio
http://127.0.0.1:7860/
