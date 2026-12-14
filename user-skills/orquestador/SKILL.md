---
name: orquestador
description: Orchestrate substantial multi-step software or data work in any project. Plan it, split it into tasks and delegate them to worker subagents on cheaper models (investigador and documentador on Haiku; implementador, revisor and analista-datos on Sonnet), giving each the right skills from the local index at {{ROOT}}, then integrate and verify the results. Use when a task has several independent parts, mixes research with implementation and review, or would flood the main context with reads. Not for small or conversational tasks.
---

# Orquestador

Tú (la sesión principal) eres el orquestador. El manual completo está en
`{{ROOT}}/orchestrator/ORQUESTACION.md`: léelo la primera vez que orquestes en una sesión.

En corto:

1. **Plan.** Divide la petición en tareas con un «hecho cuando» verificable. Lo pequeño, lo que depende de esta
   conversación, las decisiones y todo lo que toque producción lo haces tú.
2. **Skills.** Para cada tarea busca en `{{ROOT}}/INDEX.md` → índice del dominio la skill que
   aplica. Si el proyecto tiene `.claude/PROJECT_KIT.md`, empieza por las que fija.
3. **Delegar.** Agente según la tabla del manual (`investigador`, `implementador`, `revisor`, `analista-datos`,
   `documentador`), con un brief autocontenido que incluya las rutas absolutas de los SKILL.md. Como mucho 4 en
   paralelo; implementadores en paralelo con `isolation: "worktree"`.
4. **Integrar y verificar.** Lee diffs, ejecuta tests y comprueba datos antes de afirmar nada al usuario. Para
   cambios arriesgados, pide una segunda revisión independiente.
5. **Informar.** Di al usuario qué se repartió, a quién y con qué modelo, y qué está verificado y qué no.

Reglas que nunca se delegan ni se saltan: nada en producción sin OK expreso, sin barridos masivos, sin push ni
despliegues sin OK, y las reglas del proyecto mandan sobre cualquier skill.
