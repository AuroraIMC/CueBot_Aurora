# Sprint 1 — CueBot_Aurora

Resumen
-------
En este sprint se realizan dos entregables, uno que lee .txt y el otro lee .pdf,
ambos generan respuestas basadas en los prompts en el codigo.


Requisitos
----------
- Python 3.8+
- Windows (instrucciones de activación incluidas)
- Clave de Gemini en el archivo raíz `.env`:
  GEMINI_API_KEY=tu_api_key_aqui

Instalación
-----------
1. Crear y activar entorno virtual (PowerShell):
   ```ps1
   python -m venv env
   .\env\Scripts\Activate.ps1
   pip install -r sprint_1/requirements.txt
   ```
   En CMD:
   ```cmd
   .\env\Scripts\activate
   pip install -r sprint_1/requirements.txt
   ```


Uso
---
Ejecutar conversacion_1:
```ps1
python sprint_1\conversacion_1.py
```

Ejecutar conversacion_2 (usa `cuento.pdf` por defecto):
```ps1
python sprint_1\conversacion_2.py
```
