#!/usr/bin/env python3
"""Edita un video con un estilo guardado: saca silencios, vertical 9:16, subtítulos.
Uso: editar.py "Mis videos/clip.mp4" nombre-del-estilo
Salida: Exportados/<clip>_<estilo>.mp4"""
import json, re, subprocess, sys, tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

def run(cmd, check=True):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(r.stderr[-2000:])
    return r

def duracion(f):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(f)]).stdout)

def tramos_con_voz(video, db, min_s):
    s = run(["ffmpeg", "-i", video, "-af", f"silencedetect=n={db}dB:d={min_s}",
             "-f", "null", "-"], check=False).stderr
    ini = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", s)]
    fin = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", s)]
    total, tramos, cursor = duracion(video), [], 0.0
    for a, b in zip(ini, fin + [total] * (len(ini) - len(fin))):
        if a - cursor > 0.15:
            tramos.append((cursor, a))
        cursor = max(cursor, b - 0.05)
    if total - cursor > 0.15:
        tramos.append((cursor, total))
    return tramos or [(0, total)]

def srt_time(t):
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return f"{h:02}:{m:02}:{s:06.3f}".replace(".", ",")

def hacer_srt(video, palabras_por_linea, mayus, destino):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("Sin faster-whisper: salteo subtítulos (corré scripts/instalar.sh)")
        return False
    seg, _ = WhisperModel("small", compute_type="int8").transcribe(video, word_timestamps=True)
    pal = [w for s in seg for w in s.words]
    bloques = []
    for i in range(0, len(pal), palabras_por_linea):
        g = pal[i:i + palabras_por_linea]
        txt = " ".join(w.word.strip() for w in g)
        bloques.append(f"{len(bloques)+1}\n{srt_time(g[0].start)} --> {srt_time(g[-1].end)}\n"
                       f"{txt.upper() if mayus else txt}\n")
    destino.write_text("\n".join(bloques))
    return bool(bloques)

def hex_ass(h):  # #RRGGBB -> &HBBGGRR&
    h = h.lstrip("#")
    return f"&H{h[4:6]}{h[2:4]}{h[0:2]}&"

def main(video, nombre):
    est = json.loads((BASE / "estilos" / f"{nombre}.json").read_text())
    reg, sub = est["reglas_propias"], est["subtitulos"]
    Path(BASE / "Exportados").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        # 1) cortar silencios
        sin = tmp / "sin_silencios.mp4"
        if reg.get("quitar_silencios", True):
            t = tramos_con_voz(video, reg["umbral_silencio_db"], reg["silencio_min_s"])
            f = "".join(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];"
                        f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[a{i}];"
                        for i, (a, b) in enumerate(t))
            f += "".join(f"[v{i}][a{i}]" for i in range(len(t))) + f"concat=n={len(t)}:v=1:a=1[v][a]"
            run(["ffmpeg", "-y", "-i", video, "-filter_complex", f, "-map", "[v]", "-map", "[a]", str(sin)])
        else:
            sin = Path(video)
        # 2) subtítulos
        srt, vf = tmp / "subs.srt", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
        if hacer_srt(str(sin), sub["palabras_por_linea"], sub["mayusculas"], srt):
            al = {"abajo": 2, "centro": 10, "arriba": 6}.get(sub["posicion"], 10)
            vf += (f",subtitles={srt}:force_style='FontName={sub['fuente'].split('-')[0]},"
                   f"FontSize={sub['tamano']//2},Bold=1,PrimaryColour={hex_ass(sub['color'])},"
                   f"OutlineColour={hex_ass(sub['contorno'])},Outline=3,Alignment={al}'")
        salida = BASE / "Exportados" / f"{Path(video).stem}_{nombre}.mp4"
        run(["ffmpeg", "-y", "-i", str(sin), "-vf", vf, "-c:v", "libx264", "-crf", "20",
             "-c:a", "aac", str(salida)])
        print("Listo:", salida)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
