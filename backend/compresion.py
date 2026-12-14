"""Piezas compartidas por el servidor y el menú contextual de Windows."""
from pathlib import Path

OUTPUT_DIR = Path.home() / "Documents" / "NotebookLM_Audio"

# Solo audio: mono, 16 kHz, MP3 a 32 kbps. La pista de video se descarta (-vn).
PARAMETROS = ["-vn", "-ac", "1", "-ar", "16000", "-c:a", "libmp3lame", "-b:a", "32k"]


def comando_ffmpeg(entrada: str, salida: str) -> list[str]:
    return ["ffmpeg", "-hide_banner", "-i", entrada, *PARAMETROS, "-n", salida]


def ruta_salida(nombre_original: str, carpeta: Path = OUTPUT_DIR) -> Path:
    """Nombre seguro y sin pisar archivos: solo el nombre base, nunca rutas."""
    base = Path(Path(nombre_original).name.replace("\\", "/")).name
    base = Path(base).stem.strip(". ") or "audio"
    carpeta.mkdir(parents=True, exist_ok=True)
    destino = carpeta / f"{base}_comprimido.mp3"
    n = 2
    while destino.exists():
        destino = carpeta / f"{base}_comprimido_{n}.mp3"
        n += 1
    return destino
