---
name: clonar-edicion
description: Analiza un reel de referencia cuadro por cuadro, guarda su estilo de edición y edita los videos del usuario con ese estilo. Usar al pedir "sacá el ADN", "editá este video con el estilo X" o dar feedback de edición.
---
Carpeta de trabajo: `Agente de edicion/` (Referencias, Mis videos, Exportados, estilos, scripts).

## Sacar el ADN
1. `python3 "Agente de edicion/scripts/analizar_referencia.py" "Agente de edicion/Referencias/<video>" <nombre>`
2. Mirá los cuadros de `estilos/<nombre>_frames/` y completá `estilos/<nombre>.json`: cortes y ritmo, tipografía, colores, posición y entrada de subtítulos, planos/encuadre, sonido, estructura del guion. Resumí en pocas líneas qué lo caracteriza.

## Editar
`python3 "Agente de edicion/scripts/editar.py" "Agente de edicion/Mis videos/<clip>" <nombre>` (saca silencios, 9:16, subtítulos según el JSON). Si el estilo pide más (fondo, posición variable, animaciones, tomas del usuario), ampliá `editar.py` o generá los filtros FFmpeg necesarios. Respetá `reglas_propias`.

## Feedback
Traducí cada comentario (lo que gustó, lo que no, qué hacer) a cambios en el JSON/script y re-editá. Cuando el usuario diga "guardá este estilo", dejá el JSON final con todas las correcciones acumuladas.
