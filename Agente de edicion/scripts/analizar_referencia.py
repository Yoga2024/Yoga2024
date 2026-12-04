#!/usr/bin/env python3
"""Saca el ADN de un reel de referencia: cortes/ritmo, colores, audio y cuadros clave.
Uso: analizar_referencia.py Referencias/video.mp4 nombre-del-estilo
Genera estilos/<nombre>.json y estilos/<nombre>_frames/ (cuadros para que Claude los mire)."""
import json, re, subprocess, sys
from collections import Counter
from pathlib import Path

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def main(video, nombre):
    out = Path(__file__).resolve().parent.parent / "estilos"
    frames = out / f"{nombre}_frames"
    frames.mkdir(parents=True, exist_ok=True)

    p = json.loads(run(["ffprobe", "-v", "error", "-print_format", "json",
                        "-show_format", "-show_streams", video]).stdout)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    dur = float(p["format"]["duration"])
    num, den = v["r_frame_rate"].split("/")

    # Cortes de escena
    r = run(["ffmpeg", "-i", video, "-vf", "select='gt(scene,0.3)',showinfo", "-f", "null", "-"])
    cortes = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    tramos = [b - a for a, b in zip([0] + cortes, cortes + [dur])]

    # Cuadros: uno por segundo (máx 40) para que Claude los analice visualmente
    paso = max(1, int(dur / 40) + 1)
    run(["ffmpeg", "-y", "-i", video, "-vf", f"fps=1/{paso},scale=540:-2",
         str(frames / "f_%03d.jpg")])

    # Colores dominantes (cuadros 16x16 cuantizados)
    cont = Counter()
    raw = subprocess.run(["ffmpeg", "-i", video, "-vf", "fps=2,scale=16:16", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    for i in range(0, len(raw) - 2, 3):
        cont[tuple((c // 32) * 32 + 16 for c in raw[i:i + 3])] += 1
    paleta = ["#%02x%02x%02x" % c for c, _ in cont.most_common(6)]

    # Audio: silencios y volumen
    s = run(["ffmpeg", "-i", video, "-af", "silencedetect=n=-35dB:d=0.3", "-f", "null", "-"]).stderr
    silencios = len(re.findall("silence_start", s))
    vol = re.search(r"mean_volume: (-?[\d.]+) dB",
                    run(["ffmpeg", "-i", video, "-af", "volumedetect", "-f", "null", "-"]).stderr)

    estilo = {
        "nombre": nombre,
        "referencia": str(video),
        "duracion_s": round(dur, 2),
        "resolucion": f"{v['width']}x{v['height']}",
        "fps": round(int(num) / int(den), 2),
        "ritmo": {"cortes": len(cortes),
                  "duracion_media_plano_s": round(sum(tramos) / len(tramos), 2),
                  "plano_mas_corto_s": round(min(tramos), 2),
                  "marcas_de_corte_s": [round(c, 2) for c in cortes]},
        "colores_dominantes": paleta,
        "audio": {"volumen_medio_db": float(vol.group(1)) if vol else None,
                  "pausas_detectadas": silencios},
        "frames_dir": str(frames),
        # Claude completa esto mirando los cuadros (Paso 3 de la guía):
        "subtitulos": {"fuente": "Montserrat-ExtraBold", "tamano": 64, "color": "#FFFFFF",
                       "contorno": "#000000", "posicion": "centro", "palabras_por_linea": 3,
                       "mayusculas": True, "animacion": "pop"},
        "reglas_propias": {"quitar_silencios": True, "umbral_silencio_db": -35,
                           "silencio_min_s": 0.35, "tomas_a_no_usar": [], "colores_si": [],
                           "fondo": None},
        "notas": "Claude: completá con encuadres, tipografía y estructura del guion."
    }
    (out / f"{nombre}.json").write_text(json.dumps(estilo, indent=2, ensure_ascii=False))
    print(json.dumps(estilo, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
