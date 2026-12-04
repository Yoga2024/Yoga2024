# Agente de edición con Claude

Sistema de la guía de @ezee.editor. Carpetas: `Referencias/` (reels que te gustan), `Mis videos/` (tus tomas), `Exportados/` (resultado), `estilos/` (ADN guardado), `scripts/`.

1. `bash scripts/instalar.sh` (FFmpeg, Python, faster-whisper).
2. Descargá un reel y ponelo en `Referencias/`.
3. Pedile a Claude: "Analizá el reel de Referencias cuadro por cuadro... guardalo como estilo <nombre>" (usa la skill `clonar-edicion`).
4. Poné tu video en `Mis videos/`.
5. "Editá el video de Mis videos con el estilo <nombre>. Sacale silencios y muletillas, poné subtítulos como en la referencia y guardalo en Exportados."
6. Corregí con feedback (mejor por audio) y repetí. Al final: "Guardá este estilo con todas las correcciones".

Tips: 2–3 estilos máximo; esfuerzo bajo para analizar, alto para editar; no te obsesiones.
