# NotebookLM Compressor

Convierte videos y audios largos, como clases grabadas o webinars, en un **MP3 liviano de solo voz** para subirlo a NotebookLM. Todo pasa en tu computadora: el archivo no se sube a ningún servicio de terceros.

## El problema

NotebookLM acepta como fuente archivos de hasta **200 MB o 500.000 palabras**, lo que ocurra primero ([ayuda oficial](https://support.google.com/notebooklm/answer/16215270)). Una clase grabada en video de dos o tres horas suele pesar más de 1 GB. Los conversores en línea obligan a subir el material a un tercero, y abrir archivos tan grandes en el navegador suele colgar la pestaña.

## Qué hace

Extrae solo el audio y lo convierte con [FFmpeg](https://ffmpeg.org/) a **MP3 mono, 16 kHz, 32 kbps** (`-vn -ac 1 -ar 16000 -b:a 32k`). A ese ritmo, una hora de audio ocupa unos 14 MB, así que una clase de varias horas entra cómoda en el límite de 200 MB. La pista de video se descarta: el resultado sirve para que NotebookLM transcriba la voz, no para ver la clase.

Hay dos formas de usarlo:

1. **Extensión de Chrome + servidor local.** El servidor (FastAPI, en `127.0.0.1:8000`) recibe el archivo desde la extensión, corre FFmpeg y muestra el progreso. El resultado se guarda en `Documentos/NotebookLM_Audio` y se puede descargar desde la extensión.
2. **Clic derecho en Windows**, sobre cualquier archivo de audio o video: «Comprimir para NotebookLM».

## Privacidad

- El archivo viaja solo entre la extensión y el servidor de tu propia máquina (`127.0.0.1`).
- El servidor acepta pedidos únicamente de extensiones de Chrome: una página web abierta en el navegador no puede usarlo.
- Lo único que se descarga de internet es la tipografía de la interfaz (Google Fonts).

## Instalación

Requisitos: Python 3.10 o superior y FFmpeg en el PATH.

```bash
cd backend
pip install -r requirements.txt
uvicorn server:app --host 127.0.0.1 --port 8000
```

**Extensión:** en `chrome://extensions`, activá el modo de desarrollador, tocá «Cargar descomprimida» y elegí la carpeta `extension`.

**Botón «Encender servidor» (opcional, Windows):** corré `backend/INSTALAR_CONECTOR_CHROME.bat`. Te va a pedir el ID de la extensión, que aparece en `chrome://extensions`. Lo pide porque Chrome asigna un ID distinto en cada computadora. `APAGAR_SERVIDOR.bat` cierra solo el proceso que escucha en el puerto 8000.

**Clic derecho (opcional, Windows):** en `install_context_menu.reg`, reemplazá `C:\\RUTA\\notebooklm-compressor` por tu carpeta y abrí el archivo. La entrada aparece solo en archivos de audio y video, y solo para tu usuario.

## Estado y límites

- Se probó en Linux con pruebas automáticas (`backend/tests`), que comprimen un audio sintético y verifican el bloqueo a páginas web y los nombres de archivo con rutas. Los scripts `.bat`, `.vbs` y `.reg` son para Windows y no tienen pruebas automáticas.
- Reducir el peso no evita el otro límite de NotebookLM, el de 500.000 palabras: una grabación muy larga puede superarlo igual.
- Las versiones anteriores del README atribuían a los 16 kHz una «transcripción superior» y citaban una prueba (de 1,57 GB a 38 MB en 5 minutos). Esa prueba no está documentada en el repositorio. Lo comprobable es que 16 kHz mono conserva la banda de la voz humana y ocupa muy poco.
- Los archivos de salida no pisan los existentes: si el nombre ya existe, se agrega `_2`, `_3`, etc.

## Historial

- **1.1:**
  - CORS restringido a extensiones;
  - nombres de archivo saneados y sin sobrescritura;
  - se limpia el temporal si falla la escritura;
  - FFmpeg sin video (`-vn`) y sin bloqueo de la salida estándar;
  - el menú contextual solo aparece en archivos de audio y video;
  - el conector pide el ID de la extensión;
  - el apagado cierra solo el servidor;
  - se quitaron rutas personales y bytecode;
  - se agregaron pruebas y CI, y el README pasó al español.
- **1.0:** primera versión.

---

*Investigación de Marcelo, basada en evidencia y a la espera de la revisión de sus pares.*
