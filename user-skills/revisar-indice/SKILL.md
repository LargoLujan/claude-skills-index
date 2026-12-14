---
name: revisar-indice
description: Review or apply changes to the local skills index at {{ROOT}}. Check pinned skills for upstream updates, archived or deleted sources, license changes and usage; research new candidates; write a proposal under reviews/; or apply an approved proposal. Use when the user asks to review, refresh or update the skills index, or to look at or apply a pending index proposal.
---

# Revisar el índice de skills

Raíz: `{{ROOT}}`. La revisión automática corre cada dos semanas (tarea programada que lanza
`tools/refresh.ps1` o `tools/refresh.sh`). Esta skill sirve para lanzarla a mano, para
revisar una propuesta y para aplicarla.

## A. Generar una propuesta (a mano)

Sigue `{{ROOT}}/orchestrator/REFRESH_PROMPT.md` tal cual. Solo escribe en `reviews/`.

## B. Revisar una propuesta pendiente

Lee la `reviews/propuesta-*.md` con `Estado: pendiente`, resúmela al usuario y pregunta qué puntos aprueba.

## C. Aplicar lo aprobado (solo con OK del usuario)

1. Edita `catalog.json`: añade, quita o cambia entradas (`mode` vendor/link, `summary` en castellano, `caution`).
   Para actualizar una skill a la versión de origen: `python tools/sync_skills.py --update --only <nombre>`.
2. `python tools/sync_skills.py` y borra la carpeta de las skills quitadas en `domains/<dominio>/skills/`.
3. `python tools/audit_skills.py`: lee los scripts nuevos o cambiados y apunta la revisión en `review` del catálogo.
   Si algo es sospechoso, no lo incluyas y díselo al usuario.
4. `python skills_index.py build` y `python skills_index.py install` (regenera los índices y reinstala).
5. `python skills_index.py doctor` y enseña el resultado al usuario.
6. Cambia la cabecera de la propuesta a `Estado: aplicada el <fecha>` (o `descartada`) y añade al final qué se hizo.

Los MCP y plugins propuestos nunca se instalan desde aquí sin un OK aparte y explícito.
