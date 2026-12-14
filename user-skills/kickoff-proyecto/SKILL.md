---
name: kickoff-proyecto
description: Start or onboard a project using the local skills index at {{ROOT}}. Analyze the repo or the idea; choose the stack, the index skills, the worker agents, and the MCP servers and plugins to use; then write .claude/PROJECT_KIT.md as a proposal the user approves. Use when the user starts a new project, opens an unfamiliar repo, or asks which skills or tools to use for a project.
---

# Arranque de proyecto

Objetivo: que cada proyecto parta de una decisión explícita sobre qué skills, agentes y herramientas usar, guardada
en `.claude/PROJECT_KIT.md`, y que el orquestador la use después.

## Pasos

1. **Reglas existentes primero.** Lee el `CLAUDE.md` del repo, sus skills (`.claude/skills/`), su `.mcp.json` y la
   memoria relevante.
   Si el repo trae sus propias skills o un protocolo de despliegue, mandan sobre el índice.
2. **Qué es el proyecto.**
   - Repo existente: detecta el stack (package.json, pyproject, *.csproj, notebooks, *.SemanticModel, pipelines…),
     la estructura y cómo se prueba y despliega.
   - Proyecto nuevo: si falta información, pregunta lo mínimo (objetivo, stack previsto, dónde se despliega) con una
     sola ronda de preguntas.
3. **Elegir del índice.** Lee `{{ROOT}}/INDEX.md` y los índices de los dominios que apliquen.
   Escoge solo lo que se va a usar (normalmente 4-10 skills). Respeta el «Ojo» de cada una.
4. **Equipo.** Indica qué agentes encajan (`investigador`, `implementador`, `revisor`, `analista-datos`,
   `documentador`) y si alguna tarea típica del proyecto necesita otro modelo.
5. **Herramientas.** De `{{ROOT}}/MCP_CATALOG.md`: qué MCP ya instalados sirven y cuáles
   recomendados convendría añadir **a nivel de proyecto**, y si conviene activar algún dominio del índice como plugin
   del proyecto.
6. **Escribir la propuesta.** Rellena
   `{{ROOT}}/orchestrator/templates/PROJECT_KIT.template.md` y guárdalo como
   `.claude/PROJECT_KIT.md`. Si ya existe, no lo sobrescribas: escribe `.claude/PROJECT_KIT.propuesta.md` y
   explica las diferencias.
7. **Pedir OK.** Resume la propuesta al usuario. No instales MCP ni plugins ni toques `CLAUDE.md` sin su OK.
   Con OK, puedes añadir al `CLAUDE.md` del repo una línea que remita a `.claude/PROJECT_KIT.md`.
