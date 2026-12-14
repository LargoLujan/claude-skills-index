# Catálogo

> Generado por `tools/build_index.py`. No editar a mano: edita `catalog.json` y regenera.

121 skills que se descargan a un commit fijado · 60 solo enlazadas · 29 servidores MCP recomendados · 12 dominios.

## Ingeniería de datos (`data-engineering`)

Spark/PySpark, Delta Lake, dbt, Airflow, SQL y optimización, modelado dimensional, calidad de datos, streaming.

| Skill | Para qué | Origen | Licencia |
|---|---|---|---|
| **cosmosdb-datamodeling** | Modelado NoSQL para Azure Cosmos DB: requisitos de acceso y modelo de datos con patrones habituales. | [github/awesome-copilot@caab1f6](https://github.com/github/awesome-copilot/tree/caab1f623bb68a330f294a11279597d7ae7be737/skills/cosmosdb-datamodeling) | MIT |
| **gx-configure-expectations** | Convertir checks de calidad descritos en lenguaje natural en una suite de Great Expectations. | [fivetran/great_expectations@f4404de](https://github.com/fivetran/great_expectations/tree/f4404de2401a33b930fab8f79a0d01da980dc231/great_expectations/.agents/skills/gx-configure-expectations) | Apache-2.0 |
| **postgresql-table-design** | Diseño y revisión de esquemas PostgreSQL: tipos, índices, restricciones y patrones de rendimiento. | [wshobson/agents@c80732d](https://github.com/wshobson/agents/tree/c80732de69211d21e6b6c7a8d46988f8d71b1df5/plugins/database-design/skills/postgresql-table-design) | MIT |
| **redis-core** | Modelado en Redis: elección de estructura de datos y convenciones de nombres de claves. | [redis/agent-skills@e7bf13a](https://github.com/redis/agent-skills/tree/e7bf13aca33b8c94b52b97512008d4f14c8cf5e9/skills/redis-core) | MIT |
| **spark-optimization** | Rendimiento de Spark: particionado, skew/salting, broadcast, AQE, caché y memoria. | [wshobson/agents@156b7a5](https://github.com/wshobson/agents/tree/156b7a5e7a8b93642628a339ee4039c925b34c7f/plugins/data-engineering/skills/spark-optimization) | MIT |
| **sql-code-review** | Revisión de T-SQL/SQL: seguridad (inyección), rendimiento, legibilidad y mantenibilidad. | [github/awesome-copilot@143a3d9](https://github.com/github/awesome-copilot/tree/143a3d976b3c1603cc8932984d5e1f28501cb5fc/skills/sql-code-review) | MIT |
| **sql-object-impact-analysis** | Qué se rompe si cambio una tabla, vista o procedimiento: dependencias e impacto. | [github/awesome-copilot@143a3d9](https://github.com/github/awesome-copilot/tree/143a3d976b3c1603cc8932984d5e1f28501cb5fc/skills/sql-object-impact-analysis) | MIT |
| **sql-optimization** | Optimizar consultas SQL: índices, planes de ejecución, anti-patrones, paginación. | [github/awesome-copilot@143a3d9](https://github.com/github/awesome-copilot/tree/143a3d976b3c1603cc8932984d5e1f28501cb5fc/skills/sql-optimization) | MIT |
| **sql-server-table-reconciliation** | Comparar la misma tabla entre dos instancias SQL Server: filas que faltan, columnas distintas, deriva de esquema. | [github/awesome-copilot@143a3d9](https://github.com/github/awesome-copilot/tree/143a3d976b3c1603cc8932984d5e1f28501cb5fc/skills/sql-server-table-reconciliation) | MIT |
| airflow (Astronomer) (enlace) | Escribir, depurar y probar DAGs; migración Airflow 2→3. | https://github.com/astronomer/agents | — |
| data-architect (enlace) | Arquitectura de datos: Kimball, Inmon, Data Vault, medallion, data mesh, productos de datos y gobierno. | https://github.com/magnus919/agent-skills/tree/main/data-architect | MIT |
| databricks (enlace) | Structured streaming, Lakeflow y DBSQL (licencia Databricks: no copiable). | https://github.com/databricks/databricks-agent-skills | — |
| dbt-agent-skills (enlace) | Skills oficiales de dbt: modelado, tests unitarios, state/defer, diagnóstico de jobs. | https://github.com/dbt-labs/dbt-agent-skills | — |
| kafka-flink (Confluent) (enlace) | Cliente Kafka en Python, Schema Registry y Flink SQL. | https://github.com/confluentinc/agent-skills | — |
| postgres-best-practices (enlace) | Unas 30 reglas de Postgres (índices, JSONB, locking, RLS). | https://github.com/supabase/agent-skills/tree/main/skills/supabase-postgres-best-practices | — |
| spark-performance-agent (enlace) | Subagente de diagnóstico de jobs Spark lentos. | https://github.com/github/awesome-copilot/blob/main/agents/spark-performance.agent.md | — |

MCP: dbt, postgres-pro.

## Microsoft Fabric, Power BI y Azure data (`microsoft-data`)

Fabric (Lakehouse, notebooks, pipelines), Power BI, DAX, Power Query M, TMDL, Azure Data Factory/Synapse.

| Skill | Para qué | Origen | Licencia |
|---|---|---|---|
| **dataflows-cli** | Dataflows Gen2 y lenguaje M (Power Query). | [microsoft/skills-for-fabric@6c11ad5](https://github.com/microsoft/skills-for-fabric/tree/6c11ad58c25992e5d1435ce7cd80d217d5598a31/skills/dataflows-cli) | MIT |
| **deployment-pipelines-authoring-cli** | Deployment pipelines de Fabric y diff de definiciones de items entre etapas. | [microsoft/skills-for-fabric@6c11ad5](https://github.com/microsoft/skills-for-fabric/tree/6c11ad58c25992e5d1435ce7cd80d217d5598a31/skills/deployment-pipelines-authoring-cli) | MIT |
| **e2e-medallion-architecture** | Arquitectura medallion (bronze/silver/gold) de punta a punta en Fabric. | [microsoft/skills-for-fabric@6c11ad5](https://github.com/microsoft/skills-for-fabric/tree/6c11ad58c25992e5d1435ce7cd80d217d5598a31/skills/e2e-medallion-architecture) | MIT |
| **fabric-cli-core** | Fabric CLI (fab) oficial: workspaces, items, notebooks, OneLake, autenticación segura y buenas prácticas. | [microsoft/fabric-cli@a840115](https://github.com/microsoft/fabric-cli/tree/a840115d2b183e017c3dd483c451f326ff27a8a4/.ai-assets/skills/fabric-cli-core) | MIT |
| **fabric-cli-powerbi** | Fabric CLI para Power BI: refresh, historial, DAX por API, rebind de informes y gateways. | [microsoft/fabric-cli@0df9393](https://github.com/microsoft/fabric-cli/tree/0df9393d89639533c06d5961186dc1e276983178/.ai-assets/skills/fabric-cli-powerbi) | MIT |
| **git-integration-operations-cli** | Integración Git de workspaces de Fabric: conectar, commit, update, conflictos. | [microsoft/skills-for-fabric@6c11ad5](https://github.com/microsoft/skills-for-fabric/tree/6c11ad58c25992e5d1435ce7cd80d217d5598a31/skills/git-integration-operations-cli) | MIT |
| **power-bi-data-modeling-best-practices** | Modelado en Power BI: esquema en estrella, relaciones, cardinalidad, tablas de fechas. | [github/awesome-copilot@143a3d9](https://github.com/github/awesome-copilot/tree/143a3d976b3c1603cc8932984d5e1f28501cb5fc/instructions/power-bi-data-modeling-best-practices.instructions.md) | MIT |
| **power-bi-dax-best-practices** | Buenas prácticas de DAX: variables, CALCULATE, iteradores, rendimiento. | [github/awesome-copilot@143a3d9](https://github.com/github/awesome-copilot/tree/143a3d976b3c1603cc8932984d5e1f28501cb5fc/instructions/power-bi-dax-best-practices.instructions.md) | MIT |
| **power-bi-devops-alm-best-practices** | ALM de Power BI: PBIP, control de versiones, CI/CD y despliegues. | [github/awesome-copilot@143a3d9](https://github.com/github/awesome-copilot/tree/143a3d976b3c1603cc8932984d5e1f28501cb5fc/instructions/power-bi-devops-alm-best-practices.instructions.md) | MIT |
| **power-bi-model-design-review** | Revisión de diseño de modelos Power BI: estrella, relaciones, modos de almacenamiento y rendimiento. | [github/awesome-copilot@caab1f6](https://github.com/github/awesome-copilot/tree/caab1f623bb68a330f294a11279597d7ae7be737/skills/power-bi-model-design-review) | MIT |
| **power-bi-performance-troubleshooting** | Diagnóstico sistemático de rendimiento en Power BI: modelo, DAX, visuales y capacidad. | [github/awesome-copilot@caab1f6](https://github.com/github/awesome-copilot/tree/caab1f623bb68a330f294a11279597d7ae7be737/skills/power-bi-performance-troubleshooting) | MIT |
| **power-bi-security-rls-best-practices** | Seguridad en Power BI: RLS estático y dinámico, OLS, pruebas de roles. | [github/awesome-copilot@143a3d9](https://github.com/github/awesome-copilot/tree/143a3d976b3c1603cc8932984d5e1f28501cb5fc/instructions/power-bi-security-rls-best-practices.instructions.md) | MIT |
| **powerbi-modeling** | Flujo de modelado Power BI (estrella, medidas DAX, RLS) sobre el MCP de Power BI Modeling. | [github/awesome-copilot@143a3d9](https://github.com/github/awesome-copilot/tree/143a3d976b3c1603cc8932984d5e1f28501cb5fc/skills/powerbi-modeling) | MIT |
| **powerbi-report-cli** | Informes Power BI en PBIR/PBIP: planificación, diseño, páginas y visuales, publicación y rebind. Sucesora oficial de la skill de informes de Rui Romano. | [microsoft/skills-for-fabric@6c11ad5](https://github.com/microsoft/skills-for-fabric/tree/6c11ad58c25992e5d1435ce7cd80d217d5598a31/skills/powerbi-report-cli) | MIT |
| **semantic-model-authoring** | Modelos semánticos: TMDL, DAX, Direct Lake, refresco y despliegue. | [microsoft/skills-for-fabric@6c11ad5](https://github.com/microsoft/skills-for-fabric/tree/6c11ad58c25992e5d1435ce7cd80d217d5598a31/skills/semantic-model-authoring) | MIT |
| **spark-cli** | Notebooks y Spark en Fabric: notebookutils, Livy, vistas materializadas, triage de errores de Spark. | [microsoft/skills-for-fabric@6c11ad5](https://github.com/microsoft/skills-for-fabric/tree/6c11ad58c25992e5d1435ce7cd80d217d5598a31/skills/spark-cli) | MIT |
| **sqldb-cli** | SQL Database de Fabric (transaccional) con T-SQL: crear, consultar y diagnosticar. Complementa a sqldw-cli. | [microsoft/skills-for-fabric@6c11ad5](https://github.com/microsoft/skills-for-fabric/tree/6c11ad58c25992e5d1435ce7cd80d217d5598a31/skills/sqldb-cli) | MIT |
| **sqldw-cli** | Warehouse y SQL endpoint de Fabric con T-SQL. | [microsoft/skills-for-fabric@6c11ad5](https://github.com/microsoft/skills-for-fabric/tree/6c11ad58c25992e5d1435ce7cd80d217d5598a31/skills/sqldw-cli) | MIT |
| **variable-library-cli** | Variable libraries de Fabric: valores por entorno y referencias. | [microsoft/skills-for-fabric@6c11ad5](https://github.com/microsoft/skills-for-fabric/tree/6c11ad58c25992e5d1435ce7cd80d217d5598a31/skills/variable-library-cli) | MIT |
| azure-kusto (enlace) | KQL para ADX y Eventhouse. | https://github.com/microsoft/skills/tree/main/.github/plugins/azure-skills/skills/azure-kusto | — |
| fabric-lakehouse (enlace) | Visión general del Lakehouse (skills-for-fabric lo cubre mejor). | https://github.com/github/awesome-copilot/tree/main/skills/fabric-lakehouse | — |
| power-bi-agentic-development (data-goblin) (enlace) | El mejor contenido de TMDL, DAX, M y BPA de la comunidad. | https://github.com/data-goblin/power-bi-agentic-development | — |
| skills-for-fabric (resto) (enlace) | Migración ADF/Synapse, Eventhouse y otras skills oficiales; instalable como plugin (añade MCP remotos que duplican Power BI Modeling). | https://github.com/microsoft/skills-for-fabric | — |

MCP: ★ microsoft-learn, ★ fabric, ★ fabric-rti, ★ powerbi-modeling, dax-performance-tuner, fabric-iq, powerbi-remote.

## Análisis de datos y ML (`data-analysis`)

pandas/polars, estadística, EDA, ML, notebooks, series temporales, análisis científico.

| Skill | Para qué | Origen | Licencia |
|---|---|---|---|
| **data-context-extractor** | Generar una skill de contexto del propio proyecto (tablas, grano, joins) para que Claude no invente columnas. | [anthropics/knowledge-work-plugins@8444efc](https://github.com/anthropics/knowledge-work-plugins/tree/8444efcd48f7012f09797778a36a33e73d0861f4/data/skills/data-context-extractor) | Apache-2.0 |
| **exploratory-data-analysis** | EDA local y acotado: perfil de CSV/JSON, nulos, fuga de datos y sensibilidad a outliers. | [K-Dense-AI/claude-scientific-skills@a92663a](https://github.com/K-Dense-AI/claude-scientific-skills/tree/a92663a0214b3b9fa1ba6b958284ffd919c00a0c/skills/exploratory-data-analysis) | MIT |
| **explore-data** | Perfilar una tabla o dataset: distribuciones, nulos, cardinalidad, anomalías. | [anthropics/knowledge-work-plugins@8444efc](https://github.com/anthropics/knowledge-work-plugins/tree/8444efcd48f7012f09797778a36a33e73d0861f4/data/skills/explore-data) | Apache-2.0 |
| **jupyter-notebook** | Crear y refactorizar notebooks .ipynb reproducibles (experimento o tutorial) con plantillas y checklist. | [openai/skills@7796342](https://github.com/openai/skills/tree/77963424cd7687fd52e5fcfdd3f08d826ab9b1ab/skills/.curated/jupyter-notebook) | Apache-2.0 |
| **polars** | DataFrames rápidos con Polars (lazy, expresiones, joins). | [K-Dense-AI/claude-scientific-skills@1549884](https://github.com/K-Dense-AI/claude-scientific-skills/tree/154988403bb5a18e9d3c0ce4e6d5e2e4b184a298/skills/polars) | MIT |
| **query** | DuckDB: consultar CSV, Parquet o JSON locales con SQL (p. ej. exports de un Lakehouse). | [duckdb/duckdb-skills@7feda8e](https://github.com/duckdb/duckdb-skills/tree/7feda8e01e22bc0886c86123f3884947e36d8c69/skills/query) | MIT |
| **read-file** | DuckDB: leer y explorar un fichero de datos local. | [duckdb/duckdb-skills@7feda8e](https://github.com/duckdb/duckdb-skills/tree/7feda8e01e22bc0886c86123f3884947e36d8c69/skills/read-file) | MIT |
| **scikit-learn** | Machine learning con scikit-learn: pipelines, validación, clasificación y clustering. | [K-Dense-AI/claude-scientific-skills@1549884](https://github.com/K-Dense-AI/claude-scientific-skills/tree/154988403bb5a18e9d3c0ce4e6d5e2e4b184a298/skills/scikit-learn) | MIT |
| **sql-queries** | Escribir SQL correcto y eficiente en varios dialectos (incluido T-SQL). | [anthropics/knowledge-work-plugins@8444efc](https://github.com/anthropics/knowledge-work-plugins/tree/8444efcd48f7012f09797778a36a33e73d0861f4/data/skills/sql-queries) | Apache-2.0 |
| **statistical-analysis** | Elegir el contraste adecuado, comprobar supuestos y reportar efectos e intervalos. | [K-Dense-AI/claude-scientific-skills@1549884](https://github.com/K-Dense-AI/claude-scientific-skills/tree/154988403bb5a18e9d3c0ce4e6d5e2e4b184a298/skills/statistical-analysis) | MIT |
| **statsmodels** | Modelos estadísticos y econometría con statsmodels (regresión, GLM, series temporales). | [K-Dense-AI/claude-scientific-skills@1549884](https://github.com/K-Dense-AI/claude-scientific-skills/tree/154988403bb5a18e9d3c0ce4e6d5e2e4b184a298/skills/statsmodels) | MIT |
| **validate-data** | Revisar un análisis antes de compartirlo: cuadres, sesgos, errores típicos. | [anthropics/knowledge-work-plugins@8444efc](https://github.com/anthropics/knowledge-work-plugins/tree/8444efcd48f7012f09797778a36a33e73d0861f4/data/skills/validate-data) | Apache-2.0 |
| analyzing-data (Astronomer) (enlace) | Preguntas de negocio contra un warehouse con caché de consultas (sin soporte Fabric). | https://github.com/astronomer/agents/tree/main/skills/analyzing-data | — |
| claude-scientific-skills (resto) (enlace) | EDA, aeon (series temporales), SHAP y 170 skills científicas más. | https://github.com/K-Dense-AI/claude-scientific-skills | — |
| huggingface-datasets (enlace) | Datasets del Hub de Hugging Face. | https://github.com/huggingface/skills | — |

MCP: ★ markitdown, duckdb, jupyter.

## Desarrollo web (`web-development`)

React/Next.js, Vue, Svelte, TypeScript, CSS/Tailwind, rendimiento, backend Node/Python, APIs.

| Skill | Para qué | Origen | Licencia |
|---|---|---|---|
| **analyzing-dotnet-performance** | Detecta unos 50 antipatrones de rendimiento en .NET: async, memoria, LINQ, regex y E/S. | [dotnet/skills@32c3eca](https://github.com/dotnet/skills/tree/32c3eca5c127cc8ae81e2c1a961eb3fbf78884a9/plugins/dotnet-diag/skills/analyzing-dotnet-performance) | MIT |
| **api-design-principles** | Principios de diseño de APIs REST y GraphQL, con checklist y plantilla de revisión de especificaciones. | [wshobson/agents@be57c0b](https://github.com/wshobson/agents/tree/be57c0b2e3c05c528ca6132b87410b385718775f/plugins/backend-development/skills/api-design-principles) | MIT |
| **aspnet-core** | Construir y revisar apps ASP.NET Core: Minimal APIs, MVC, Blazor, SignalR, gRPC, seguridad y upgrades. | [openai/skills@c207989](https://github.com/openai/skills/tree/c207989386b30063bcecaf6b1977d761b244732e/skills/.curated/aspnet-core) | Apache-2.0 |
| **async-python-patterns** | Patrones asyncio en Python: concurrencia, cancelación y cuándo elegir async o sync. | [wshobson/agents@7e2fb55](https://github.com/wshobson/agents/tree/7e2fb559cf4b824b27f1fec49fe88f7511066d26/plugins/python-development/skills/async-python-patterns) | MIT |
| **core-web-vitals** | Core Web Vitals (LCP, INP, CLS): diagnóstico y mejoras; complementa performance. | [addyosmani/web-quality-skills@afa8da9](https://github.com/addyosmani/web-quality-skills/tree/afa8da942115f2961fdbfa80807ea0b232ff6c00/skills/core-web-vitals) | MIT |
| **dotnet-backend-patterns** | Patrones backend en C#/.NET: DI, EF Core, Dapper, caché con Redis, configuración y xUnit. | [wshobson/agents@47a5dbc](https://github.com/wshobson/agents/tree/47a5dbc3f9c2661c6afb13638f80d4a4d4449040/plugins/dotnet-contribution/skills/dotnet-backend-patterns) | MIT |
| **dotnet-webapi** | Endpoints de Web API en ASP.NET Core: semántica HTTP, OpenAPI, ficheros .http y manejo global de errores. | [dotnet/skills@2d163bb](https://github.com/dotnet/skills/tree/2d163bb6003b74973c8a6e90f06011abf502dd32/plugins/dotnet-aspnetcore/skills/dotnet-webapi) | MIT |
| **fastapi** | Convenciones actuales de FastAPI (Annotated, dependencias, Pydantic, streaming). | [fastapi/fastapi@1ca09c1](https://github.com/fastapi/fastapi/tree/1ca09c13584ca45aa0921e5e40b31d49c5e3135a/fastapi/.agents/skills/fastapi) | MIT |
| **migrate-dotnet9-to-dotnet10** | Migra de .NET 9 a .NET 10 resolviendo cambios incompatibles en C# 14, ASP.NET Core 10 y EF Core 10. | [dotnet/skills@05aeb65](https://github.com/dotnet/skills/tree/05aeb657e67426e62603002f1d9e9675a59e471b/plugins/dotnet-upgrade/skills/migrate-dotnet9-to-dotnet10) | MIT |
| **modern-csharp** | C# moderno según TFM y LangVersion (C# 13/14), sin forzar reescrituras ni previews. | [managedcode/dotnet-skills@e78020b](https://github.com/managedcode/dotnet-skills/tree/e78020b0e1aa62dd7ddb3e1d3695d445a93e8369/catalog/Tools/Modern-CSharp/skills/modern-csharp) | MIT |
| **optimizing-ef-core-queries** | Revisión y optimización de acceso a datos con EF Core: N+1, tracking, índices y consultas compiladas. | [dotnet/skills@7ce04b1](https://github.com/dotnet/skills/tree/7ce04b13cb1f1b44663fcfe271f3b4a347a719f1/plugins/dotnet-data/skills/optimizing-ef-core-queries) | MIT |
| **performance** | Rendimiento web estilo Lighthouse: carga, recursos, caché, imágenes. | [addyosmani/web-quality-skills@afa8da9](https://github.com/addyosmani/web-quality-skills/tree/afa8da942115f2961fdbfa80807ea0b232ff6c00/skills/performance) | MIT |
| **protobuf-grpc-api-review** | Revisa cambios en .proto y gRPC: compatibilidad wire/JSON, evolución de esquema y despliegue mixto. | [github/awesome-copilot@5ffd821](https://github.com/github/awesome-copilot/tree/5ffd821817791c7972eccafc8c31c53ac1ebbedf/skills/protobuf-grpc-api-review) | MIT |
| **shadcn** | Componentes shadcn/ui: añadir, componer, estilar con Tailwind v4 y registries. | [shadcn-ui/ui@d75a96a](https://github.com/shadcn-ui/ui/tree/d75a96ab781f3d659be1ad287347d5887ce9f2fc/skills/shadcn) | MIT |
| **vercel-react-best-practices** | Más de 40 reglas de rendimiento React/Next.js por impacto (waterfalls, bundle, RSC, re-renders). | [vercel-labs/agent-skills@063bee9](https://github.com/vercel-labs/agent-skills/tree/063bee94c3f4df8453406c830b0a7df0f2860278/skills/react-best-practices) | MIT |
| **web-quality-audit** | Auditoría web con evidencia: rendimiento, accesibilidad, SEO, buenas prácticas y Lighthouse 13. | [addyosmani/web-quality-skills@c6b06ad](https://github.com/addyosmani/web-quality-skills/tree/c6b06ad1285cd6b129b58455b2eec96ab6b67fa7/skills/web-quality-audit) | MIT |
| accessibility / seo (Addy Osmani) (enlace) | Resto de web-quality-skills. | https://github.com/addyosmani/web-quality-skills | — |
| cloudflare-workers (enlace) | Buenas prácticas de Cloudflare Workers. | https://github.com/cloudflare/skills | — |
| composition-patterns (enlace) | Patrones de composición en React: componentes compuestos, estado en providers, sin props booleanas. | https://github.com/vercel-labs/agent-skills/tree/main/skills/composition-patterns | MIT (solo en el frontmatter) |
| modern-web-guidance (enlace) | Patrones modernos de la plataforma web con datos de compatibilidad (Chrome/Edge). | https://github.com/GoogleChrome/modern-web-guidance | — |
| nextjs (enlace) | Skills oficiales de Next.js (next-dev-loop, cache components). | https://github.com/vercel/next.js/tree/canary/skills | — |
| node / fastify (Matteo Collina) (enlace) | Node con TypeScript y APIs con Fastify. | https://github.com/mcollina/skills | — |
| svelte (enlace) | Plugin oficial de Svelte 5 con MCP. | https://github.com/sveltejs/ai-tools | — |
| vue-best-practices (enlace) | Buenas prácticas de Vue 3. | https://github.com/vuejs-ai/skills | — |

MCP: chrome-devtools, shadcn, next-devtools.

## Desarrollo móvil (`mobile-development`)

React Native/Expo, Flutter, Swift/SwiftUI, Kotlin/Compose.

| Skill | Para qué | Origen | Licencia |
|---|---|---|---|
| **compose-performance-audit** | Auditoría de rendimiento de Jetpack Compose: recomposiciones y estabilidad. | [new-silvermoon/awesome-android-agent-skills@82900ea](https://github.com/new-silvermoon/awesome-android-agent-skills/tree/82900eacc8dbe13de93c6310af27b9df4b2bd2f6/.github/skills/performance/compose-performance-audit) | Apache-2.0 |
| **maui** | .NET MAUI en Android, iOS, macOS y Windows: Shell, MVVM, handlers, ciclo de vida y antipatrones. | [managedcode/dotnet-skills@44d445f](https://github.com/managedcode/dotnet-skills/tree/44d445fe90da579137488917bc83b8398dc58378/catalog/Frameworks/MAUI/skills/maui) | MIT |
| **swiftui-pro** | Revisión de SwiftUI de Paul Hudson: APIs modernas, deprecaciones, rendimiento (necesita macOS para compilar). | [twostraws/SwiftUI-Agent-Skill@be297ff](https://github.com/twostraws/SwiftUI-Agent-Skill/tree/be297ff80dddec529af1f9b1f1f114aab6c9d11c/swiftui-pro) | MIT |
| android-skills (enlace) | Skills oficiales de Android (Compose, Navigation 3, edge-to-edge). | https://github.com/android/skills | — |
| expo (enlace) | Plugin oficial de Expo (25 skills + MCP); se actualiza a diario. | https://github.com/expo/skills | — |
| flutter (enlace) | Plugin oficial del equipo de Flutter con MCP de Dart. | https://github.com/flutter/skills | — |
| react-native-best-practices (enlace) | Rendimiento en React Native (Callstack): FPS, TTI, Hermes, FlashList. | https://github.com/callstackincubator/agent-skills | — |
| react-native-skills (enlace) | React Native y Expo: rendimiento de listas, animaciones con Reanimated, navegación nativa y monorepos. | https://github.com/vercel-labs/agent-skills/tree/main/skills/react-native-skills | MIT (solo en el frontmatter) |
| swift-concurrency (enlace) | Concurrencia estricta de Swift 6. | https://github.com/AvdLee/Swift-Concurrency-Agent-Skill | — |

MCP: mobile-mcp.

## Desarrollo de escritorio (`desktop-development`)

Electron, Tauri, .NET (WPF/WinUI/MAUI), Qt/PySide.

| Skill | Para qué | Origen | Licencia |
|---|---|---|---|
| **avalonia** | Avalonia 11/12: bindings compilados, MVVM, controles propios, dispatcher, trimming y AOT. | [managedcode/dotnet-skills@2f5041d](https://github.com/managedcode/dotnet-skills/tree/2f5041d5ce425ee9a31292f070601e07f76124c4/catalog/Frameworks/Avalonia/skills/avalonia) | MIT |
| **mvvm** | MVVM con CommunityToolkit.Mvvm para WPF, WinUI y MAUI: ViewModels, comandos, mensajería y antipatrones. | [managedcode/dotnet-skills@a39e295](https://github.com/managedcode/dotnet-skills/tree/a39e29555b34cfa8b7baeb030bbe01839b00427a/catalog/Libraries/MVVM-Toolkit/skills/mvvm) | MIT |
| **native-feel-cross-platform-desktop** | Elegir y diseñar entre Electron, Tauri o nativo para que la app se sienta nativa. | [yetone/native-feel-skill@9bd88c6](https://github.com/yetone/native-feel-skill/tree/9bd88c6378e1a80a4da165f3ee7bebb761a74945/) | MIT |
| **winui** | WinUI 3 y Windows App SDK: MVVM, empaquetado MSIX, navegación, ventanas y x:Bind. | [managedcode/dotnet-skills@e78020b](https://github.com/managedcode/dotnet-skills/tree/e78020b0e1aa62dd7ddb3e1d3695d445a93e8369/catalog/Frameworks/WinUI/skills/winui) | MIT |
| **winui3-migration-guide** | Migración de UWP a WinUI 3: mapeo de APIs, DispatcherQueue, AppWindow, XamlRoot y errores típicos. | [github/awesome-copilot@dcc2ee1](https://github.com/github/awesome-copilot/tree/dcc2ee10865be640ef3ef2d3abed57336ad7564a/skills/winui3-migration-guide) | MIT |
| **wpf** | WPF: MVVM, binding, threading y estructura de aplicaciones. | [managedcode/dotnet-skills@8f26916](https://github.com/managedcode/dotnet-skills/tree/8f26916118d9ad737db167bf1cd032455414b0c0/catalog/Frameworks/WPF/skills/wpf) | MIT |
| dotnet-maui (enlace) | Plugin oficial de .NET MAUI. | https://github.com/dotnet/skills | — |
| qt (enlace) | Skills oficiales de Qt (QML, C++), con MCP de documentación. | https://github.com/TheQtCompanyRnD/agent-skills | — |
| tauri (enlace) | 39 skills de Tauri 2 (sin licencia: no copiable). | https://github.com/dchuk/claude-code-tauri-skills | — |
| windbg (enlace) | Skills oficiales de WinDbg: triage de crashes, heap, deadlocks, kernel y depuración TTD. | https://github.com/microsoft/win-dev-skills | — |

## UX/UI y diseño (`ux-ui-design`)

Diseño de interfaces, sistemas de diseño, Figma, accesibilidad WCAG, UX writing, branding.

| Skill | Para qué | Origen | Licencia |
|---|---|---|---|
| **accessibility-review** | Revisión de accesibilidad WCAG de una interfaz. | [anthropics/knowledge-work-plugins@8444efc](https://github.com/anthropics/knowledge-work-plugins/tree/8444efcd48f7012f09797778a36a33e73d0861f4/design/skills/accessibility-review) | Apache-2.0 |
| **design-critique** | Crítica de diseño estructurada: usabilidad, jerarquía y consistencia a partir de Figma o una captura. | [anthropics/knowledge-work-plugins@2d6f7e2](https://github.com/anthropics/knowledge-work-plugins/tree/2d6f7e22dd25593f0f748010430ef86f19659735/design/skills/design-critique) | Apache-2.0 |
| **design-handoff** | Especificaciones de traspaso a desarrollo: tokens, props, estados, breakpoints y animaciones. | [anthropics/knowledge-work-plugins@2d6f7e2](https://github.com/anthropics/knowledge-work-plugins/tree/2d6f7e22dd25593f0f748010430ef86f19659735/design/skills/design-handoff) | Apache-2.0 |
| **design-system** | Definir o auditar un sistema de diseño: tokens, componentes, consistencia. | [anthropics/knowledge-work-plugins@8444efc](https://github.com/anthropics/knowledge-work-plugins/tree/8444efcd48f7012f09797778a36a33e73d0861f4/design/skills/design-system) | Apache-2.0 |
| **frontend-design** | Interfaces web con diseño cuidado y no genérico (tipografía, color, composición). | [anthropics/skills@8a1541c](https://github.com/anthropics/skills/tree/8a1541c4a3ffa5a20a5a91de0dcf3f0bab1d1ef4/skills/frontend-design) | Apache-2.0 |
| **ux-copy** | Microcopy: botones, errores, estados vacíos, tono. | [anthropics/knowledge-work-plugins@8444efc](https://github.com/anthropics/knowledge-work-plugins/tree/8444efcd48f7012f09797778a36a33e73d0861f4/design/skills/ux-copy) | Apache-2.0 |
| accessibility (Addy Osmani) (enlace) | WCAG 2.2 práctico. | https://github.com/addyosmani/web-quality-skills/tree/main/skills/accessibility | — |
| design (plugin completo) (enlace) | design-critique, user-research, research-synthesis, design-handoff (trae MCP remotos). | https://github.com/anthropics/knowledge-work-plugins/tree/main/design | — |
| figma (enlace) | Skills oficiales de Figma + MCP remoto (sin licencia; necesita asiento Dev/Full). | https://github.com/figma/mcp-server-guide | — |
| ui-ux-pro-max (enlace) | Base de datos de estilos, paletas y tipografías (muy popular; revisar scripts antes). | https://github.com/nextlevelbuilder/ui-ux-pro-max-skill | — |
| ux-writing (enlace) | Microcopy accesible en 417 líneas. | https://github.com/content-designer/ux-writing-skill | — |

MCP: figma.

## Ciberseguridad (`cybersecurity`)

Código seguro, OWASP, threat modeling, análisis estático, secretos, dependencias, seguridad cloud, respuesta a incidentes.

| Skill | Para qué | Origen | Licencia |
|---|---|---|---|
| **agentic-actions-auditor** | Audita workflows de GitHub Actions que ejecutan agentes de IA: inyección de prompt y sandbox peligroso. | [trailofbits/skills@123037e](https://github.com/trailofbits/skills/tree/123037ec8aed26f0d86327cc39137ee5043e5deb/plugins/agentic-actions-auditor/skills/agentic-actions-auditor) | CC-BY-SA-4.0 |
| **azure-compliance** | Auditoría de cumplimiento en Azure (azqr, Resource Graph, Key Vault, Entra). | [microsoft/azure-skills@bff9370](https://github.com/microsoft/azure-skills/tree/bff93703c0b9665feee3f128143d23da0f6083c3/skills/azure-compliance) | MIT |
| **github-actions-hardening** | Seguridad de workflows de GitHub Actions: inyección, pull_request_target, fijación por SHA y permisos. | [github/awesome-copilot@df56634](https://github.com/github/awesome-copilot/tree/df566343b3a685e821f8ebe8ea70a2a8eb8b857b/skills/github-actions-hardening) | MIT |
| **security-review** | Revisión de seguridad de código basada en OWASP: inyección, authn/z, cripto, SSRF, deserialización. | [getsentry/skills@0c464f4](https://github.com/getsentry/skills/tree/0c464f411bdfb8d4c12314b36264d06cb2f60270/skills/security-review) | CC-BY-SA-4.0 |
| **security-threat-model** | Threat model anclado al repo: fronteras de confianza, rutas de abuso y mitigaciones. | [openai/skills@49f948f](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/security-threat-model) | Apache-2.0 |
| **semgrep** | Ejecutar Semgrep bien: rulesets, configuración, triage y fusión de resultados SARIF. | [trailofbits/skills@82fe822](https://github.com/trailofbits/skills/tree/82fe8226252622fa807643bdca1710901198553a/plugins/static-analysis/skills/semgrep) | CC-BY-SA-4.0 |
| claude-security (enlace) | Escaneo de seguridad multiagente oficial, mejor que /security-review (licencia propietaria). | https://github.com/anthropics/claude-plugins-official/tree/main/plugins/claude-security | — |
| secrets-gitleaks / sca-trivy (enlace) | Secretos con gitleaks y SCA con trivy (comunidad, poca tracción). | https://github.com/AgentSecOps/SecOpsAgentKit | — |
| security-audit (Cloudflare) (enlace) | Auditoría/pentest defensivo en 6 fases con hallazgos validados. | https://github.com/cloudflare/security-audit-skill | — |
| threat-model-analyst (enlace) | STRIDE-A completo con DFD (taxonomía de Microsoft TMT). | https://github.com/github/awesome-copilot/tree/main/skills/threat-model-analyst | — |
| trailofbits (resto) (enlace) | codeql, sarif-parsing, supply-chain-risk-auditor, differential-review, sharp-edges, variant-analysis. | https://github.com/trailofbits/skills | — |

MCP: snyk, semgrep.

## DevOps y cloud (`devops-cloud`)

Docker, Kubernetes, Terraform/Bicep, CI/CD (GitHub Actions, Azure Pipelines), observabilidad, FinOps.

| Skill | Para qué | Origen | Licencia |
|---|---|---|---|
| **appinsights-instrumentation** | Instrumentación con Application Insights y OpenTelemetry (ASP.NET Core, Node, Python) y Bicep. | [microsoft/azure-skills@4190e7d](https://github.com/microsoft/azure-skills/tree/4190e7d253e59ee1557bcae9ed13a5d8c06263a9/skills/appinsights-instrumentation) | MIT |
| **azure-deployment-preflight** | Validación previa de despliegues Bicep: bicep build, what-if, permisos y azd provision --preview. | [github/awesome-copilot@4214189](https://github.com/github/awesome-copilot/tree/421418928715158da3610571cb9e9cbb18d4747d/skills/azure-deployment-preflight) | MIT |
| **azure-devops-cli** | az devops: pipelines, repos, PRs, variables y service endpoints (complementa el MCP de Azure DevOps). | [github/awesome-copilot@143a3d9](https://github.com/github/awesome-copilot/tree/143a3d976b3c1603cc8932984d5e1f28501cb5fc/skills/azure-devops-cli) | MIT |
| **azure-diagnostics** | Diagnóstico de producción en Azure: App Service, Container Apps, Functions, AKS, VM y Service Bus. | [microsoft/azure-skills@5aa6e04](https://github.com/microsoft/azure-skills/tree/5aa6e04819634ca4945ef57d6aa059eb4f5944e7/skills/azure-diagnostics) | MIT |
| **azure-pipelines-generator** | Generar YAML de Azure Pipelines: esquema, tareas, plantillas, multi-stage. | [akin-ozer/cc-devops-skills@276af75](https://github.com/akin-ozer/cc-devops-skills/tree/276af751e659315aaf56d3ad13d7c26f4e72e28a/devops-skills-plugin/skills/azure-pipelines-generator) | Apache-2.0 |
| **azure-verified-modules** | Requisitos de Azure Verified Modules (AVM) para módulos Terraform de Azure certificables. | [hashicorp/agent-skills@4451cec](https://github.com/hashicorp/agent-skills/tree/4451ceca5456e79cc776efee96a744f7ac96e5bf/plugins/terraform/skills/azure-verified-modules) | MPL-2.0 |
| **cost-analysis** | Análisis de costes de Azure con Cost Management (FinOps). | [microsoft/azure-skills@bff9370](https://github.com/microsoft/azure-skills/tree/bff93703c0b9665feee3f128143d23da0f6083c3/.github/plugins/azure-cost/skills/cost-analysis) | MIT |
| **docker-build-strategies** | Dockerfiles multi-stage, caché de capas e imágenes pequeñas. | [docker/skills@3e1cbd1](https://github.com/docker/skills/tree/3e1cbd179989c2c193f3e4e6553a655907c2003b/skills/docker-build-strategies) | Apache-2.0 |
| **terraform-style-guide** | Guía de estilo oficial de Terraform. | [hashicorp/agent-skills@f706481](https://github.com/hashicorp/agent-skills/tree/f706481af9b8fedb66de909f6243ad29601afa0c/plugins/terraform/skills/terraform-style-guide) | MPL-2.0 |
| azure-skills (resto) (enlace) | azure-prepare, azure-validate, azure-deploy (escribe en Azure), azure-diagnostics, cost-optimization. | https://github.com/microsoft/azure-skills | — |
| grafana (enlace) | OpenTelemetry, alertas y dashboards de Grafana. | https://github.com/grafana/skills | — |
| observability (wshobson) (enlace) | SLO, error budgets, tracing distribuido, diseño de pipelines. | https://github.com/wshobson/agents | — |
| terraform (resto) (enlace) | terraform-test, refactor-module, azure-verified-modules, search-import. | https://github.com/hashicorp/agent-skills | — |

MCP: ★ azure, ★ azure-devops, terraform, kubernetes.

## Testing y QA (`testing-qa`)

Playwright e2e, tests unitarios e integración, testing visual, rendimiento y carga.

| Skill | Para qué | Origen | Licencia |
|---|---|---|---|
| **coverage-analysis** | Interpreta cobertura .NET (Cobertura, ramas, CRAP) y señala el código que bloquea el objetivo. | [dotnet/skills@9864ca7](https://github.com/dotnet/skills/tree/9864ca798f9448ef954ad1f05baf0dfca6501d51/plugins/dotnet-test/skills/coverage-analysis) | MIT |
| **playwright-best-practices** | Unas 40 guías de Playwright: locators, fixtures, tests inestables, CI, regresión visual, accesibilidad. | [currents-dev/playwright-best-practices-skill@283d5cb](https://github.com/currents-dev/playwright-best-practices-skill/tree/283d5cbc5d11aac1abda058b16ad22c317d54dc0/playwright-best-practices) | MIT |
| **playwright-cli** | Playwright desde la línea de comandos (tests, tracing, mocking). | [microsoft/playwright-cli@b85c7a7](https://github.com/microsoft/playwright-cli/tree/b85c7a736bb473bf55b584e54a09ffa698d6d871/skills/playwright-cli) | Apache-2.0 |
| **property-based-testing** | Tests por propiedades (Hypothesis y similares) para encontrar casos límite. | [trailofbits/skills@82fe822](https://github.com/trailofbits/skills/tree/82fe8226252622fa807643bdca1710901198553a/plugins/property-based-testing/skills/property-based-testing) | CC-BY-SA-4.0 |
| **test-anti-patterns** | Auditoría de tests .NET: sin aserciones, inestables, excepciones tragadas, duplicados; por severidad. | [dotnet/skills@e191d40](https://github.com/dotnet/skills/tree/e191d40e12424533bf60573b91e5c41d04c50640/plugins/dotnet-test/skills/test-anti-patterns) | MIT |
| **test-gap-analysis** | Pseudo-mutación en .NET: detecta cambios de producción que tus tests no cazarían. | [dotnet/skills@3b4ec85](https://github.com/dotnet/skills/tree/3b4ec85cfe6dddc62564db6783593ca1cc293cd0/plugins/dotnet-test/skills/test-gap-analysis) | MIT |
| k6 (enlace) | Pruebas de carga y rendimiento con k6 (oficial de Grafana). | https://github.com/grafana/skills/tree/main/skills/grafana-k6 | — |
| mutation-testing (enlace) | Medir la calidad de una suite con tests de mutación. | https://github.com/trailofbits/skills | — |
| webapp-testing (enlace) | Playwright en Python sobre apps locales (solapa con el MCP). | https://github.com/anthropics/skills/tree/main/skills/webapp-testing | — |

MCP: ★ playwright, k6.

## Ingeniería de software (flujos de trabajo) (`software-engineering`)

TDD, depuración sistemática, planificación, refactoring, git.

| Skill | Para qué | Origen | Licencia |
|---|---|---|---|
| **architecture** | Crea y evalúa ADR: decisiones técnicas con alternativas, trade-offs y consecuencias. | [anthropics/knowledge-work-plugins@2d6f7e2](https://github.com/anthropics/knowledge-work-plugins/tree/2d6f7e22dd25593f0f748010430ef86f19659735/engineering/skills/architecture) | Apache-2.0 |
| **architecture-patterns** | Patrones backend: Clean, Hexagonal y DDD (bounded contexts, ciclos de dependencias entre capas). | [wshobson/agents@be57c0b](https://github.com/wshobson/agents/tree/be57c0b2e3c05c528ca6132b87410b385718775f/plugins/backend-development/skills/architecture-patterns) | MIT |
| **changelog-automation** | Changelog y notas de versión: Keep a Changelog, Conventional Commits, semver y plantillas de CI. | [wshobson/agents@be57c0b](https://github.com/wshobson/agents/tree/be57c0b2e3c05c528ca6132b87410b385718775f/plugins/documentation-generation/skills/changelog-automation) | MIT |
| **cloud-design-patterns** | 42 patrones cloud para sistemas distribuidos: resiliencia, mensajería y seguridad, con guía de selección. | [github/awesome-copilot@f8c2b32](https://github.com/github/awesome-copilot/tree/f8c2b3214033a1b6134bce9129b59cc5b0440b66/skills/cloud-design-patterns) | MIT |
| **documentation** | Redacta documentación técnica: README, docs de API y arquitectura, guías de onboarding y runbooks. | [anthropics/knowledge-work-plugins@4fa3cb9](https://github.com/anthropics/knowledge-work-plugins/tree/4fa3cb92e2942d6594200fa8d2c800708e086072/engineering/skills/documentation) | Apache-2.0 |
| **documentation-writer** | Documentación técnica con el marco Diátaxis: tutorial, guía, referencia y explicación, con esquema previo. | [github/awesome-copilot@caab1f6](https://github.com/github/awesome-copilot/tree/caab1f623bb68a330f294a11279597d7ae7be737/skills/documentation-writer) | MIT |
| **domain-modeling** | Modelo de dominio del proyecto: glosario GLOSSARY.md y registro de ADR con formatos definidos. | [mattpocock/skills@d80fa0f](https://github.com/mattpocock/skills/tree/d80fa0f4ebe0c5714af0adf8670336065233ecc6/skills/engineering/domain-modeling) | MIT |
| **git-advanced-workflows** | Git avanzado: rebase interactivo, cherry-pick, bisect, worktrees y reflog, con recuperación. | [wshobson/agents@7e2fb55](https://github.com/wshobson/agents/tree/7e2fb559cf4b824b27f1fec49fe88f7511066d26/plugins/developer-essentials/skills/git-advanced-workflows) | MIT |
| **improve-codebase-architecture** | Detecta módulos superficiales, informe HTML de candidatos y entrevista guiada para profundizarlos. | [mattpocock/skills@d80fa0f](https://github.com/mattpocock/skills/tree/d80fa0f4ebe0c5714af0adf8670336065233ecc6/skills/engineering/improve-codebase-architecture) | MIT |
| **receiving-code-review** | Atender feedback de revisión con verificación técnica: sin acuerdo ciego, YAGNI y orden de implementación. | [obra/superpowers@3fb7597](https://github.com/obra/superpowers/tree/3fb75974186ea7fada621d8ab77b3b02169baf57/skills/receiving-code-review) | MIT |
| **refactor** | Refactor quirúrgico sin cambiar comportamiento: code smells, pasos pequeños y cuándo no refactorizar. | [github/awesome-copilot@bb146c0](https://github.com/github/awesome-copilot/tree/bb146c059f3c9818cbaa79fe366d013fe487bede/skills/refactor) | MIT |
| **runbook** | Crea runbooks operativos: pasos exactos, resolución de problemas, rollback y escalado. | [anthropics/knowledge-work-plugins@2d6f7e2](https://github.com/anthropics/knowledge-work-plugins/tree/2d6f7e22dd25593f0f748010430ef86f19659735/operations/skills/runbook) | Apache-2.0 |
| **system-design** | Guía el diseño de sistemas y servicios: arquitectura, límites de servicio, APIs y modelado de datos. | [anthropics/knowledge-work-plugins@4fa3cb9](https://github.com/anthropics/knowledge-work-plugins/tree/4fa3cb92e2942d6594200fa8d2c800708e086072/engineering/skills/system-design) | Apache-2.0 |
| **systematic-debugging** | Depuración por causa raíz en 4 fases, con trazado hacia atrás y bisección de tests que ensucian estado. | [obra/superpowers@22f0b46](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/systematic-debugging) | MIT |
| **test-driven-development** | TDD estricto rojo-verde-refactor y anti-patrones de testing. | [obra/superpowers@8ca22db](https://github.com/obra/superpowers/tree/8ca22dba9a94f28898bbce59f2537ff4d87c747d/skills/test-driven-development) | MIT |
| **verification-before-completion** | Exige evidencia (comandos ejecutados y su salida) antes de dar algo por terminado. | [obra/superpowers@8ca22db](https://github.com/obra/superpowers/tree/8ca22dba9a94f28898bbce59f2537ff4d87c747d/skills/verification-before-completion) | MIT |
| **writing-plans** | Plan de implementación por tareas pequeñas con TDD, interfaces exactas y autorrevisión contra la especificación. | [obra/superpowers@8ca22db](https://github.com/obra/superpowers/tree/8ca22dba9a94f28898bbce59f2537ff4d87c747d/skills/writing-plans) | MIT |
| code-modernization (enlace) | Modernizar código heredado: assess → map → extract-rules → transform → verify. | https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-modernization | — |
| hookify (enlace) | Crear guardarraíles (hooks) desde la conversación: bloquear comandos, exigir tests. | https://github.com/anthropics/claude-plugins-official/tree/main/plugins/hookify | — |
| mattpocock-skills (enlace) | Skills pequeñas y componibles (tdd, diagnosing-bugs, codebase-design, grill-me). | https://github.com/mattpocock/skills | — |
| pr-review-toolkit (enlace) | Subagentes silent-failure-hunter (falsos verdes) y type-design-analyzer. | https://github.com/anthropics/claude-plugins-official/tree/main/plugins/pr-review-toolkit | — |
| superpowers (plugin completo) (enlace) | Metodología completa brainstorm → plan → TDD → review; pesada en tokens. | https://github.com/obra/superpowers | — |

MCP: serena.

## IA y LLM engineering (`ai-engineering`)

Construir MCP servers, RAG, prompt engineering, evals, agentes.

| Skill | Para qué | Origen | Licencia |
|---|---|---|---|
| **agent-owasp-compliance** | Auditar un agente contra OWASP ASI Top 10: inyección, herramientas, agencia excesiva y confianza. | [github/awesome-copilot@e95bd8c](https://github.com/github/awesome-copilot/tree/e95bd8c4ba65454121f86a7ad0d3ed17ab0bcf37/skills/agent-owasp-compliance) | MIT |
| **build-mcp-server** | Construir servidores MCP: transporte (HTTP remoto, MCPB, stdio), auth, diseño de herramientas. | [anthropics/claude-plugins-official@ab024cd](https://github.com/anthropics/claude-plugins-official/tree/ab024cdcfa7ca80be204acd4907656ba5a968589/plugins/mcp-server-dev/skills/build-mcp-server) | Apache-2.0 |
| **error-discovery** | Análisis de errores de un sistema LLM: revisar trazas y construir una taxonomía de fallos. | [ai-evals-course/evals-skills@80d5f7b](https://github.com/ai-evals-course/evals-skills/tree/80d5f7b0127c7572ed9e9339937adbfd7240ffeb/skills/error-discovery) | Apache-2.0 |
| **eval-engineering** | Diseñar y auditar evals de agentes: Task Spec, verificadores independientes, calibración y multiturno. | [langchain-ai/langchain-skills@fc20103](https://github.com/langchain-ai/langchain-skills/tree/fc2010384ddb4f0ccc5317e25c82c246f7bc6bf7/config/skills/eval-engineering) | MIT |
| **eval-harness-first** | Banco de evals: análisis de errores, un grader por fallo y calibración del juez LLM (TPR/TNR). | [wshobson/agents@baa5bd7](https://github.com/wshobson/agents/tree/baa5bd7997e36e1219bfd2d7c8ca196648984c77/plugins/llm-finetuning/skills/eval-harness-first) | MIT |
| **evaluate-rag** | Evaluar un RAG por separado: recuperación (recall, precisión) y generación (fidelidad). | [ai-evals-course/evals-skills@80d5f7b](https://github.com/ai-evals-course/evals-skills/tree/80d5f7b0127c7572ed9e9339937adbfd7240ffeb/skills/evaluate-rag) | Apache-2.0 |
| **mcp-builder** | Guía de FastMCP y SDK de TypeScript, y evaluación de servidores MCP con preguntas de prueba. | [anthropics/skills@8a1541c](https://github.com/anthropics/skills/tree/8a1541c4a3ffa5a20a5a91de0dcf3f0bab1d1ef4/skills/mcp-builder) | Apache-2.0 |
| **mcp-security-audit** | Auditar .mcp.json: secretos, inyección de shell, paquetes sin versión fijada y servidores no aprobados. | [github/awesome-copilot@727ff2e](https://github.com/github/awesome-copilot/tree/727ff2edbeba95fac8a7a7be4ff34f72fd605012/skills/mcp-security-audit) | MIT |
| **multi-reviewer-patterns** | Revisión paralela multidimensional: asignar revisores, deduplicar hallazgos y calibrar severidad. | [wshobson/agents@a5ab5d8](https://github.com/wshobson/agents/tree/a5ab5d8f31256c0c03b0accb228cf238c11b4ed8/plugins/agent-teams/skills/multi-reviewer-patterns) | MIT |
| **verify-agent-action** | Revisión adversarial de acciones de agente: repetición, parámetros cambiados y revisores correlados. | [github/awesome-copilot@f83a8a9](https://github.com/github/awesome-copilot/tree/f83a8a942cfeaec67a6159d10e92bcfcc2d7f683/skills/verify-agent-action) | MIT |
| **write-judge-prompt** | Escribir un LLM-as-judge binario y bien acotado para un modo de fallo concreto. | [ai-evals-course/evals-skills@80d5f7b](https://github.com/ai-evals-course/evals-skills/tree/80d5f7b0127c7572ed9e9339937adbfd7240ffeb/skills/write-judge-prompt) | Apache-2.0 |
| **writing-for-agents** | Escribir para agentes: CLAUDE.md, descripciones de skills que se activen bien, coste de contexto. | [mattpocock/skills@d81f3a1](https://github.com/mattpocock/skills/tree/d81f3a183412e71a5b1e84ca21bc1a35eea03a60/skills/productivity/writing-for-agents) | MIT |
| deepeval (enlace) | Evals estilo pytest y métricas de RAG/agentes (empuja a Confident AI). | https://github.com/confident-ai/deepeval/tree/main/skills | — |
| evals-skills (resto) (enlace) | eval-audit, validate-evaluator, generate-synthetic-data, build-review-interface. | https://github.com/ai-evals-course/evals-skills | — |
| langchain-skills (enlace) | RAG, LangGraph y deep agents oficiales de LangChain. | https://github.com/langchain-ai/langchain-skills | — |
| langfuse (enlace) | Trazas, evals y gestión de prompts con Langfuse. | https://github.com/langfuse/skills | — |
| mlflow-skills (enlace) | Trazas y evaluación de agentes con MLflow (el de Fabric). | https://github.com/mlflow/skills | — |
| pydantic-ai (enlace) | Agentes tipados en Python con Pydantic AI. | https://github.com/pydantic/skills | — |

MCP: context7, langchain-docs, huggingface.

★ = uso diario del autor. Ningún MCP se instala solo.
