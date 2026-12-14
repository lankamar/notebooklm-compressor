"""Pruebas con un WAV sintético de 2 s generado en el momento (sin datos reales)."""
import importlib
import io
import math
import struct
import sys
import wave
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

ORIGEN_EXT = "chrome-extension://" + "a" * 32


def wav_sintetico(segundos=2, frecuencia=440):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(44100)
        cuadros = b"".join(
            struct.pack("<hh", v, v)
            for v in (int(8000 * math.sin(2 * math.pi * frecuencia * i / 44100)) for i in range(44100 * segundos))
        )
        w.writeframes(cuadros)
    return buf.getvalue()


@pytest.fixture
def cliente(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    import compresion
    import server
    importlib.reload(compresion)
    importlib.reload(server)
    return TestClient(server.app), compresion.OUTPUT_DIR


def test_comprime_a_mp3_mono_16k(cliente):
    c, carpeta = cliente
    r = c.post("/compress", files={"file": ("clase 1.wav", wav_sintetico(), "audio/wav")})
    assert r.status_code == 200
    job = r.json()["job_id"]
    estado = c.get(f"/status/{job}").json()
    assert estado["status"] == "completed", estado
    salida = carpeta / "clase 1_comprimido.mp3"
    assert salida.exists() and salida.stat().st_size > 0
    assert c.get(f"/download/{job}").content[:3] in (b"ID3", b"\xff\xfb", b"\xff\xf3")


def test_no_pisa_un_archivo_existente(cliente):
    c, carpeta = cliente
    for _ in range(2):
        c.post("/compress", files={"file": ("igual.wav", wav_sintetico(1), "audio/wav")})
    assert (carpeta / "igual_comprimido.mp3").exists()
    assert (carpeta / "igual_comprimido_2.mp3").exists()


@pytest.mark.parametrize("nombre", ["../../fuera.wav", "..\\..\\fuera.wav", "C:\\x\\fuera.wav"])
def test_nombres_con_rutas_quedan_en_la_carpeta(cliente, nombre):
    c, carpeta = cliente
    r = c.post("/compress", files={"file": (nombre, wav_sintetico(1), "audio/wav")})
    assert r.json()["output_filename"] == "fuera_comprimido.mp3"
    assert (carpeta / "fuera_comprimido.mp3").exists()


def test_solo_la_extension_pasa_cors(cliente):
    c, _ = cliente
    web = c.get("/ping", headers={"Origin": "https://pagina-cualquiera.example"})
    ext = c.get("/ping", headers={"Origin": ORIGEN_EXT})
    assert "access-control-allow-origin" not in web.headers
    assert ext.headers.get("access-control-allow-origin") == ORIGEN_EXT
