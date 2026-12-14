# Fuentes y catálogos

Dónde buscar skills, plugins y servidores MCP, y cuánto fiarse de cada sitio. Valoración de octubre de 2026.

## Catálogos de skills y plugins

| Fuente | Qué es | Confianza | Notas |
|---|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) | Repo oficial de skills | Alta | Referencia del formato. Apache-2.0 por skill, salvo docx/pdf/pptx/xlsx (source-available). |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | Marketplace oficial (viene preinstalado) | Alta | ~315 plugins, incluidos los de vendors (Figma, Expo, Qt, deepeval, MLflow, HF…). |
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) | Plugins oficiales por área (data, design, engineering…) | Alta | Incluye el plugin `engineering`. |
| [anthropics/claude-plugins-community](https://github.com/anthropics/claude-plugins-community) | Marketplace comunitario | Media | Volumen grande con escaneo automático, sin curación humana. |
| [skills.sh](https://skills.sh) + [vercel-labs/skills](https://github.com/vercel-labs/skills) | Directorio con ranking por instalaciones reales | Alta como señal | Sirve para ver qué usa la gente de verdad; tiene sección de auditorías. |
| [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills) | Lista curada | Alta-media | Buen índice de skills oficiales de vendors. |
| [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) | Lista curada (skills, hooks, flujos) | Alta | CC BY-NC-ND: solo enlazar, nunca copiar. |
| [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) | Lista | Media | Mucha tracción, sesgo hacia Composio. |
| [github/awesome-copilot](https://github.com/github/awesome-copilot) | Skills, instrucciones y agentes de la comunidad Copilot | Alta | MIT. Mucho contenido de SQL, Power BI, Azure y seguridad. |
| [microsoft/skills-for-fabric](https://github.com/microsoft/skills-for-fabric) | Skills oficiales de Fabric y Power BI | Alta | Recomendado por Learn. Envía telemetría y algunas skills escriben en el tenant. |
| claude-plugins.dev · aitmpl.com | Agregadores | Media | Descargas, estrellas e instalación en una línea. |
| skillsmp.com | Agregador masivo | Baja | Millones de skills sin verificación. |

## Catálogos de servidores MCP

| Fuente | Confianza | Notas |
|---|---|---|
| [registry.modelcontextprotocol.io](https://registry.modelcontextprotocol.io) | Alta | Registro canónico del protocolo. |
| [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) | Alta | Servidores de referencia y lista de oficiales de terceros. |
| [microsoft/mcp](https://github.com/microsoft/mcp) | Alta | Catálogo oficial de MCP de Microsoft (Azure, Fabric, Learn, DevOps…). |
| [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers) | Media | Enorme y sin verificar. |
| [smithery.ai](https://smithery.ai) | Media | Contadores de uso, pero aloja servidores como proxy: las credenciales pasan por terceros. |

## Reglas que salen de la investigación

- **Hay skills maliciosas en circulación**: el estudio ToxicSkills de Snyk (febrero de 2026) analizó 3.984 skills de
  ClawHub y skills.sh y encontró algún fallo crítico en el 13,4 % y 76 cargas maliciosas confirmadas
  (https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/). Por eso aquí solo entran skills de fuentes
  oficiales o con tracción real, fijadas a un commit y con sus scripts leídos (`AUDIT.md`).
- **Desconfiar de clones con estrellas infladas** (patrón `rNN-<owner>-awesome-claude-skills-<tema>`).
- **Muchas skills y pocos MCP**: una skill cuesta unas decenas de tokens hasta que se usa; los MCP añaden
  definiciones de herramientas. MCP por proyecto mejor que global.
- **Licencias**: MIT, Apache y BSD se copian conservando la licencia. CC-BY-SA (Trail of Bits) y MPL (HashiCorp)
  se copian sin modificar. GPL, CC-BY-NC, propietarias y repos sin licencia: solo enlazar.
