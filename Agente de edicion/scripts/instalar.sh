#!/usr/bin/env bash
# Revisa e instala lo necesario: FFmpeg, Python y faster-whisper (subtítulos automáticos).
set -e
for t in ffmpeg ffprobe python3; do
  command -v $t >/dev/null && echo "OK  $t" || echo "FALTA $t"
done
if ! command -v ffmpeg >/dev/null; then
  if command -v brew >/dev/null; then brew install ffmpeg
  elif command -v apt-get >/dev/null; then sudo apt-get install -y ffmpeg
  else echo "Instalá FFmpeg: https://ffmpeg.org/download.html"; fi
fi
python3 -m pip install --quiet faster-whisper && echo "OK  faster-whisper" || echo "AVISO: sin faster-whisper no hay subtítulos automáticos"
echo "Todo listo."
