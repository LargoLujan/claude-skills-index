# Sources and catalogs

Where to look for skills, plugins and MCP servers, and how much to trust each place. Assessed in October 2026.

## Skill and plugin catalogs

| Source | What it is | Trust | Notes |
|---|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) | Official skills repo | High | The format reference. Apache-2.0 per skill, except docx/pdf/pptx/xlsx (source-available). |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | Official marketplace (preinstalled) | High | About 315 plugins, including vendor ones (Figma, Expo, Qt, deepeval, MLflow, HF…). |
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) | Official plugins by area (data, design, engineering…) | High | Includes the `engineering` plugin. |
| [anthropics/claude-plugins-community](https://github.com/anthropics/claude-plugins-community) | Community marketplace | Medium | High volume with automated scanning, no human curation. |
| [skills.sh](https://skills.sh) + [vercel-labs/skills](https://github.com/vercel-labs/skills) | Directory ranked by real installs | High as a signal | Shows what people actually use; has an audits section. |
| [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills) | Curated list | Medium-high | Good index of official vendor skills. |
| [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) | Curated list (skills, hooks, workflows) | High | CC BY-NC-ND: link only, never copy. |
| [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) | List | Medium | Lots of traction, biased toward Composio. |
| [github/awesome-copilot](https://github.com/github/awesome-copilot) | Skills, instructions and agents from the Copilot community | High | MIT. Plenty of SQL, Power BI, Azure and security content. |
| [microsoft/skills-for-fabric](https://github.com/microsoft/skills-for-fabric) | Official Fabric and Power BI skills | High | Recommended by Learn. Sends telemetry, and some skills write to the tenant. |
| claude-plugins.dev · aitmpl.com | Aggregators | Medium | Downloads, stars and one-line installs. |
| skillsmp.com | Mass aggregator | Low | Huge numbers of unverified skills. |

## MCP server catalogs

| Source | Trust | Notes |
|---|---|---|
| [registry.modelcontextprotocol.io](https://registry.modelcontextprotocol.io) | High | The protocol's canonical registry. |
| [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) | High | Reference servers and a list of official third-party ones. |
| [microsoft/mcp](https://github.com/microsoft/mcp) | High | Microsoft's official MCP catalog (Azure, Fabric, Learn, DevOps…). |
| [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers) | Medium | Huge and unverified. |
| [smithery.ai](https://smithery.ai) | Medium | Usage counters, but it hosts servers as a proxy: credentials pass through a third party. |

## Rules that came out of the research

- **Malicious skills are in circulation**: Snyk's ToxicSkills study (February 2026) scanned 3,984 skills from ClawHub
  and skills.sh and found a critical issue in 13.4% of them, plus 76 confirmed malicious payloads
  (https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/). That is why only skills from official
  sources or with real traction get in here, pinned to a commit and with their scripts read (`AUDIT.md`).
- **Distrust clones with inflated stars** (the `rNN-<owner>-awesome-claude-skills-<topic>` pattern).
- **Many skills, few MCP servers**: a skill in this index costs nothing until it is used; MCP servers add tool
  definitions to every session. Prefer MCP servers at project scope over global.
- **Licenses**: MIT, Apache and BSD are copied keeping the license. CC-BY-SA (Trail of Bits) and MPL (HashiCorp) are
  copied unmodified. GPL, CC-BY-NC, proprietary and unlicensed repos: link only.
