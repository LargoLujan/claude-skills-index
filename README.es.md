# skills-index

**Un índice local y auditado de skills para Claude Code que casi no gasta contexto hasta que hace falta.**
Lo monté como ingeniero de datos para el día a día con Spark, SQL, Microsoft Fabric y Power BI, pero cubre 12 dominios.

[English version](README.md) · [Catálogo completo](CATALOG.md) · [Modelo de seguridad](SECURITY.md)

```bash
git clone https://github.com/LargoLujan/claude-skills-index
cd claude-skills-index
python skills_index.py setup --domains data-engineering,microsoft-data,data-analysis
```

Ese comando descarga las skills fijadas a un commit exacto, las audita, genera el índice e instala en `~/.claude`
una skill «router» mínima, cinco agentes y dos hooks. Requisitos: Python 3.9+ y git. No hay paquetes que instalar.
Con `python skills_index.py install --dry-run` ves antes exactamente qué tocaría.

## El problema

Las buenas skills están repartidas por decenas de repos. Si las cargas todas, te comes el contexto antes de empezar.
Y una skill de terceros son instrucciones (a veces scripts) escritas por desconocidos: el estudio ToxicSkills de Snyk
encontró algún fallo crítico en el 13,4 % de las 3.984 skills públicas que analizó.

## Cómo funciona

Claude solo ve siempre una skill pequeña, el router. Lo demás se queda en disco hasta que una tarea lo necesita:

| Paso | Qué lee Claude | Coste estimado |
|---|---|---|
| Siempre cargado | descripción del router (nombra tus dominios activos) | ~240 tokens |
| 1 | `INDEX.md`: la tabla de dominios | ~630 tokens (330 con tres dominios) |
| 2 | `domains/<dominio>/INDEX.md`: una línea por skill | de 420 a 1.340 tokens |
| 3 | el único `SKILL.md` elegido | lo que pese esa skill |

La primera versión del índice tenía dos niveles y una consulta de ingeniería de datos costaba unos 8.400 tokens.
La misma consulta cuesta ahora unos 1.500. Mide la tuya con `python skills_index.py build --stats`.

Qué hay hoy en el catálogo: **121 skills** fijadas a un commit, **60** recursos solo enlazados y **29** servidores
MCP (recomendados, nunca instalados por ti) en **12 dominios**. Ver [CATALOG.md](CATALOG.md).

## Órdenes

| Orden | Qué hace |
|---|---|
| `setup [--domains a,b]` | sync + audit + build + install + doctor |
| `domains` | lista los dominios y cuáles tienes activos en esta máquina |
| `sync [--update]` | descarga las skills a su commit fijado (o avanza los commits) |
| `audit` | lista scripts y patrones de riesgo de cada skill y escribe `AUDIT.md` |
| `build [--stats]` | regenera los índices y mide su coste en tokens |
| `install [--dry-run]` / `uninstall` | pone o quita router, agentes y hooks en `~/.claude` |
| `check` | compara cada commit con su origen, en solo lectura, y escribe `reviews/status-*.md` |
| `doctor` | comprueba que todo sigue siendo verdad: commits, huellas, índice, hooks, registro de uso, revisiones |

## Seguridad, en corto

- **Commit fijo**: cada skill se baja a un commit concreto; una huella del contenido detecta cambios en local.
- **Cuarentena**: una skill que trae scripts no entra al índice hasta que una persona los lee y lo apunta en
  `review` (`catalog.json`).
- **Sin redistribuir**: las skills de terceros no están en este repo. Vienen de su origen y conservan su licencia.
- **Origen en solo lectura**: la revisión programada habla con GitHub mediante `tools/ghread.py`, que solo hace GET.
- **Instalación reversible**: copia de seguridad antes de sobrescribir, manifiesto, y `uninstall` quita solo lo suyo.
- **Nada se instala solo**: los MCP y plugins son sugerencias. Decides tú.

El detalle y el modelo de amenazas están en [SECURITY.md](SECURITY.md).

## El orquestador

La sesión principal planifica, decide y verifica. Los modelos baratos hacen el trabajo de campo, cada uno con un
brief que se basta solo y con las skills del índice que tocan. Ningún agente puede lanzar otros agentes, así que el
coste no se multiplica.

| Agente | Modelo | Para qué |
|---|---|---|
| `researcher` | Haiku | buscar y resumir, solo lectura |
| `implementer` | Sonnet | un cambio acotado, verificado con tests |
| `reviewer` | Sonnet | revisar un diff contra su especificación, solo lectura |
| `data-analyst` | Sonnet | validar datos y SQL con herramientas MCP de lectura |
| `documenter` | Haiku | documentación |

El manual es [orchestrator/ORCHESTRATION.md](orchestrator/ORCHESTRATION.md). La skill `project-kickoff` escribe una
propuesta `.claude/PROJECT_KIT.md` por proyecto (qué skills, agentes y MCP usar) y no instala nada sin tu OK.

## Mantenerlo al día

`tools/refresh.ps1` (Windows) y `tools/refresh.sh` (Linux/macOS) hacen una revisión en dos fases: una comprobación
determinista sin LLM y después Claude sin interfaz, que solo puede leer, buscar y escribir una propuesta en
`reviews/`. En el README en inglés tienes cómo programarla cada dos semanas en Windows y con cron.

Un hook de SessionStart te avisa cuando hay una propuesta esperando. Aplicarla es siempre decisión tuya (skill
`review-index`).

## Añadir una skill

Añade una entrada a `catalog.json` (`"mode": "vendor"` para descargarla, `"link"` para solo enlazarla) y ejecuta
`python skills_index.py setup`. Si trae scripts, se queda en cuarentena hasta que los revises.

## Estado y límites

- Todo el repo está en inglés (catálogo, agentes, herramientas y documentación). Este README es la única página en castellano.
- La CI corre en Linux y Windows en cada push: los tests sin red y un trabajo de punta a punta con la instalación
  en un comando, la comparación con el origen contra la API real de GitHub (solo lectura), el script de la revisión
  programada, `doctor` y `uninstall`. Un flujo semanal repite la comparación para todo el catálogo y abre un issue.
- Fuera de la CI: la segunda fase de la revisión programada (Claude sin interfaz escribiendo la propuesta), que
  necesita Claude Code con sesión iniciada en tu máquina.
- Las cifras de tokens son estimaciones (4 caracteres por token), útiles para comparar diseños.

Licencia MIT para las herramientas y el catálogo. Las skills de terceros conservan la suya.
