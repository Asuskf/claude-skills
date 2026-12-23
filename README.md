# claude-skills

Skills para [Claude Code](https://code.claude.com/docs/en/skills) sobre AWS, Terraform, Docker, datos en Microsoft,
Git y GitHub, cómo trabajar con agentes y cómo construirlos con LangGraph. Se distribuyen como un
[marketplace de plugins](https://code.claude.com/docs/en/plugins): las instalas una vez y, cuando el repo cambia,
actualizas en un solo lugar. No hace falta copiar carpetas de proyecto en proyecto.

Cada skill es un especialista. Reúne buenas prácticas con la fuente oficial de cada una, cuotas y precios con fecha,
antipatrones y un checklist de revisión. Claude la carga sola cuando la tarea coincide con su `description`.

## Contenido

- [Instalación](#instalación)
- [Uso](#uso)
- [Catálogo](#catálogo)
- [Cómo está hecha una skill](#cómo-está-hecha-una-skill)
- [Contexto de tu proyecto](#contexto-de-tu-proyecto)
- [Actualizar](#actualizar)
- [Contribuir](#contribuir)

## Instalación

Requiere Claude Code reciente. Desde una sesión de Claude Code:

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install aws@asuskf-skills
/plugin install terraform@asuskf-skills
```

Instala solo los plugins que uses. Claude Code reserva para el listado de skills el 1 % del contexto; al pasarse, quita
las descripciones de las que menos usas, y una skill sin descripción casi no se activa sola. Compruébalo con `/doctor`;
`skillListingBudgetFraction` sube el límite ([docs](https://code.claude.com/docs/en/skills)).

Desde la terminal es igual:

```bash
claude plugin marketplace add Asuskf/claude-skills
claude plugin install aws@asuskf-skills --scope user
```

| Alcance | Para qué | Dónde queda |
|---|---|---|
| `user` (por defecto) | todas tus sesiones, en cualquier repo | `~/.claude/settings.json` |
| `project` | todo el equipo de un repo (se commitea) | `.claude/settings.json` |
| `local` | solo tú, en un repo | `.claude/settings.local.json` |

### Para un equipo

Para que cada persona del repo reciba el marketplace al confiar en la carpeta, agrega esto a `.claude/settings.json`
del proyecto y commitéalo:

```json
{
  "extraKnownMarketplaces": {
    "asuskf-skills": {
      "source": { "source": "github", "repo": "Asuskf/claude-skills" },
      "autoUpdate": true
    }
  },
  "enabledPlugins": {
    "aws@asuskf-skills": true,
    "terraform@asuskf-skills": true
  }
}
```

## Uso

No hace falta invocarlas: Claude elige la skill por su descripción ("agrega un secreto", "la Lambda da timeout",
"revisa este workflow de Actions"). Si quieres forzar una, usa su nombre con el prefijo del plugin:

```text
/aws:aws-secrets-manager ¿dónde guardo la clave de la API externa?
/terraform:terraform-core agrega una validación a esta variable
```

## Catálogo

<!-- catalogo:inicio -->

36 skills en 7 plugins.

### `aws`

Especialistas en servicios AWS con buenas practicas citadas, cuotas, costos y checklist.

| Skill | Para qué sirve |
|---|---|
| [`aws:aws-api-gateway-http`](plugins/aws/skills/aws-api-gateway-http/SKILL.md) | Especialista en Amazon API Gateway HTTP API (apigatewayv2). |
| [`aws:aws-aurora-serverless`](plugins/aws/skills/aws-aurora-serverless/SKILL.md) | Revisar, cambiar o depurar una base Aurora Serverless v2 PostgreSQL en Terraform y su cliente desde Lambda (p. ej. Node con pg.Pool). |
| [`aws:aws-bedrock-agentcore`](plugins/aws/skills/aws-bedrock-agentcore/SKILL.md) | Especialista en Amazon Bedrock AgentCore Runtime y Amazon ECR. |
| [`aws:aws-bedrock-kb`](plugins/aws/skills/aws-bedrock-kb/SKILL.md) | Especialista en Amazon Bedrock y en Knowledge Bases sobre S3 Vectors. |
| [`aws:aws-cloudfront-waf`](plugins/aws/skills/aws-cloudfront-waf/SKILL.md) | Revisa, diseña o cambia el borde de una app en AWS con Terraform - CloudFront con OAC hacia un bucket web (SPA y, si hay, un WebGL como Unity en una subruta), /api/* hacia una HTTP API con una cabecera secreta de origen, response headers policies (CSP, HSTS), WAFv2 con reglas gestionadas y límites por IP, ACM en us-east-1 y Route 53. |
| [`aws:aws-codebuild`](plugins/aws/skills/aws-codebuild/SKILL.md) | Especialista en AWS CodeBuild. |
| [`aws:aws-cognito`](plugins/aws/skills/aws-cognito/SKILL.md) | Especialista en Amazon Cognito user pools. |
| [`aws:aws-deteccion`](plugins/aws/skills/aws-deteccion/SKILL.md) | Revisar, cambiar o auditar la detección de una cuenta AWS en Terraform - CloudTrail multirregión y su bucket, GuardDuty con sus planes (S3, RDS, Lambda) y Security Hub CSPM con FSBP, que necesita AWS Config. |
| [`aws:aws-dynamodb`](plugins/aws/skills/aws-dynamodb/SKILL.md) | Especialista en Amazon DynamoDB. |
| [`aws:aws-gamelift-servers`](plugins/aws/skills/aws-gamelift-servers/SKILL.md) | Especialista en Amazon GameLift Servers. |
| [`aws:aws-iam-kms-secrets`](plugins/aws/skills/aws-iam-kms-secrets/SKILL.md) | Especialista en IAM y AWS KMS - roles de servicio, trust policies, mínimo privilegio, Access Analyzer, CMK separadas por dominio (datos y secretos), políticas de clave, kms:ViaService y encryption context, rotación, borrado y costo de KMS. |
| [`aws:aws-lambda`](plugins/aws/skills/aws-lambda/SKILL.md) | Especialista en AWS Lambda. |
| [`aws:aws-observabilidad-costos`](plugins/aws/skills/aws-observabilidad-costos/SKILL.md) | Especialista en observabilidad y control de costos en AWS. |
| [`aws:aws-s3`](plugins/aws/skills/aws-s3/SKILL.md) | Especialista en Amazon S3. |
| [`aws:aws-secrets-manager`](plugins/aws/skills/aws-secrets-manager/SKILL.md) | Especialista en AWS Secrets Manager y en Parameter Store para valores no secretos. |
| [`aws:aws-sqs-pipes`](plugins/aws/skills/aws-sqs-pipes/SKILL.md) | Especialista en la cadena stream de DynamoDB → EventBridge Pipe con filtro → SQS + DLQ → Lambda consumidora. |
| [`aws:aws-vpc`](plugins/aws/skills/aws-vpc/SKILL.md) | Especialista en redes de AWS (Amazon VPC y PrivateLink) para cargas serverless. |

### `terraform`

Terraform: lenguaje, CLI y proveedor AWS.

| Skill | Para qué sirve |
|---|---|
| [`terraform:terraform-aws`](plugins/terraform/skills/terraform-aws/SKILL.md) | Especialista en el proveedor AWS 6.x de Terraform (y en cuándo sumar awscc). |
| [`terraform:terraform-core`](plugins/terraform/skills/terraform-core/SKILL.md) | Especialista en el lenguaje y la CLI de Terraform 1.17 (docs de HashiCorp). |

### `contenedores`

Docker: Dockerfile, BuildKit y Buildx, Compose, CLI y daemon.

| Skill | Para qué sirve |
|---|---|
| [`contenedores:docker`](plugins/contenedores/skills/docker/SKILL.md) | Especialista en Docker - Dockerfile, build con BuildKit y Buildx, Compose, la CLI y el daemon. |

### `datos-microsoft`

Azure Synapse, Synapse Spark, Microsoft Fabric, Power BI, DAX y Power Query.

| Skill | Para qué sirve |
|---|---|
| [`datos-microsoft:azure-synapse`](plugins/datos-microsoft/skills/azure-synapse/SKILL.md) | Especialista en Azure Synapse Analytics. |
| [`datos-microsoft:azure-synapse-spark`](plugins/datos-microsoft/skills/azure-synapse-spark/SKILL.md) | Especialista a fondo en Apache Spark de Azure Synapse Analytics. |
| [`datos-microsoft:dax`](plugins/datos-microsoft/skills/dax/SKILL.md) | Especialista en el lenguaje DAX (Power BI, Analysis Services, Fabric, Power Pivot). |
| [`datos-microsoft:msft-fabric`](plugins/datos-microsoft/skills/msft-fabric/SKILL.md) | Especialista en Microsoft Fabric. |
| [`datos-microsoft:power-bi`](plugins/datos-microsoft/skills/power-bi/SKILL.md) | Especialista en Power BI, sobre todo con datos que viven en AWS (Aurora PostgreSQL, DynamoDB, S3) y reportes embebidos en una app propia. |
| [`datos-microsoft:power-query`](plugins/datos-microsoft/skills/power-query/SKILL.md) | Especialista en Power Query y M en Excel, Power BI, dataflows, Fabric y Power Platform. |

### `trabajo-con-agentes`

Buenas practicas de Claude Code, harness engineering, Harness² y subagentes.

| Skill | Para qué sirve |
|---|---|
| [`trabajo-con-agentes:buenas-practicas-claude-code`](plugins/trabajo-con-agentes/skills/buenas-practicas-claude-code/SKILL.md) | Buenas prácticas oficiales de Claude Code, que se mantienen al día solas. |
| [`trabajo-con-agentes:crear-subagentes`](plugins/trabajo-con-agentes/skills/crear-subagentes/SKILL.md) | Diseña, escribe, revisa y prueba subagentes de Claude Code (.claude/agents/*.md) y decide si conviene un subagente, una skill, un fork, un agent team, un Workflow o el Agent SDK. |
| [`trabajo-con-agentes:harness-prompting`](plugins/trabajo-con-agentes/skills/harness-prompting/SKILL.md) | Mejora prompts y la forma de trabajar con Claude Code aplicando Harness Engineering: diagnóstico por capas, definición de "hecho" verificable, alcance WIP=1, feature lists, handoff entre sesiones, maker/checker, /goal y loops, grafos. |
| [`trabajo-con-agentes:harness2`](plugins/trabajo-con-agentes/skills/harness2/SKILL.md) | Aplica Harness² (google-research/harness2), el método de recursive agent harnessing: mejorar el harness de un agente (system prompt, guardrails, memoria, guía de tools, subagentes, skills, scripts, plugins o hooks) sin tocar el modelo, con Propose–Probe–Compose. |

### `agentes-llm`

LangGraph con Claude, LangSmith, método de graph engineering y guardrails: grafos de agentes y de conocimiento, checkpointer, interrupt, PII, aprobación humana y límites.

| Skill | Para qué sirve |
|---|---|
| [`agentes-llm:graph-engineering`](plugins/agentes-llm/skills/graph-engineering/SKILL.md) | Método para diseñar los grafos con que trabajan los agentes LLM, sin atarse a un framework. |
| [`agentes-llm:guardrails`](plugins/agentes-llm/skills/guardrails/SKILL.md) | Guardrails para agentes LLM en código propio. |
| [`agentes-llm:langgraph`](plugins/agentes-llm/skills/langgraph/SKILL.md) | Especialista en LangGraph (LangChain) en Python con Claude como modelo. |
| [`agentes-llm:langsmith`](plugins/agentes-llm/skills/langsmith/SKILL.md) | Especialista en LangSmith, la plataforma de LangChain para trazar, evaluar y monitorear agentes LLM. |

### `git-github`

GitHub y Conventional Commits.

| Skill | Para qué sirve |
|---|---|
| [`git-github:conventional-commits`](plugins/git-github/skills/conventional-commits/SKILL.md) | Especialista en Conventional Commits 1.0.0. |
| [`git-github:github`](plugins/git-github/skills/github/SKILL.md) | Especialista en GitHub para repos de infraestructura y sus repos vecinos. |

<!-- catalogo:fin -->

## Cómo está hecha una skill

```text
plugins/<plugin>/skills/<skill>/
├── SKILL.md              # lo esencial: < 200 líneas, se carga cuando la skill se activa
├── references/
│   ├── practicas.md      # el detalle de cada práctica, con su fuente
│   └── fuentes.md        # qué páginas se leyeron, cuándo y qué se tomó de cada una
└── scripts/              # opcional: comprobaciones que la skill ejecuta
```

Todas siguen el mismo esquema: cuándo usarla, buenas prácticas numeradas con su fuente, cuotas y costos con fecha,
antipatrones ("no hagas / haz en su lugar") y checklist de revisión. El detalle de cada práctica se lee bajo demanda
desde `references/`, para no cargar contexto que no se usa. Más en [docs/anatomia-de-una-skill.md](docs/anatomia-de-una-skill.md).

Se escriben con una metodología fija: subagentes que leen las fuentes en paralelo, un agente que saca la conclusión
y un revisor independiente que la contrasta. La skill
[`trabajo-con-agentes:crear-subagentes`](plugins/trabajo-con-agentes/skills/crear-subagentes/SKILL.md) la describe.

## Contexto de tu proyecto

Las skills son genéricas. Lo propio de cada repo (cómo usa el servicio, sus reglas, su checklist, sus brechas) vive
**en ese repo**, en `docs/skills/<skill>.md`. Cada skill lo busca y le da prioridad. Así actualizas la parte
genérica para todos, y la parte privada nunca sale de tu proyecto. Plantilla y ejemplo en
[docs/contexto-de-proyecto.md](docs/contexto-de-proyecto.md).

## Actualizar

```text
/plugin marketplace update asuskf-skills
/reload-plugins
```

Los plugins no fijan `version`: cada commit en `main` es una versión nueva. Para que se actualicen solos, activa la
actualización automática en `/plugin` > Marketplaces o usa `"autoUpdate": true` (ver [Para un equipo](#para-un-equipo)).

Si mantienes el repo, agrega el marketplace desde tu clon local (`/plugin marketplace add ./claude-skills`). Así se
carga en el sitio, sin copia: lo que edites se ve con `/reload-plugins` y se publica con `git push`. Las skills que se
actualizan solas (`buenas-practicas-claude-code`, `harness-prompting`, `harness2`, `langgraph`) solo pueden guardar sus
cambios de esta forma.

## Contribuir

Las mejoras son bienvenidas: una práctica nueva con su fuente, una cuota que cambió, una skill nueva. Lee
[CONTRIBUTING.md](CONTRIBUTING.md). Antes de abrir un PR:

```bash
python -I scripts/validar.py        # estructura, límites, sin contenido privado; regenera el catálogo
python -I scripts/gen_docs.py       # regenera el README de cada plugin y skill
claude plugin validate .            # manifiestos del marketplace
```

El CI corre lo mismo y además [gitleaks](https://github.com/gitleaks/gitleaks).

## Licencia

[MIT](LICENSE). Las fuentes citadas en cada skill pertenecen a sus autores; aquí solo se resumen y se enlazan.
