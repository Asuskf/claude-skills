# Guardrails: prácticas con fuente

Leído el 2026-12-12. Abreviaturas de fuente (URL completa en `fuentes.md`):
- **LCG**: LangChain guardrails.
- **LCB**: LangChain middleware built-in.
- **LCC**: LangChain middleware custom.
- **GA**: repo, código y advisories de Guardrails AI.
- **GMD**: guardrails.md.

## §1. Capas y dónde va cada control

- Puntos de intercepción: antes del agente, alrededor de cada llamada al modelo y de cada tool, y después del
  agente. (LCG, intro; LCC, "Hooks")
- Hooks de LangChain (LCC):
  - de nodo: `before_agent`, `before_model`, `after_model`, `after_agent`;
  - de envoltura: `wrap_model_call`, `wrap_tool_call`.
  Los de envoltura reciben un `handler` que pueden llamar 0, 1 o varias veces. Llamarlo 0 veces corta la ejecución.
- Capas recomendadas, en orden (LCG, "Combine multiple guardrails"):
  1. filtro determinista de entrada;
  2. PII en entrada y en salida;
  3. aprobación humana para tools sensibles;
  4. chequeo con modelo al final.
- Qué capa elegir:

| Riesgo | Capa | Control típico |
|---|---|---|
| Prompt con contenido prohibido | `before_agent` | Lista, regex o clasificador |
| PII que llega al modelo o al proveedor | `before_model` | `PIIMiddleware` (entrada) |
| Respuesta insegura o fuera de política | `after_agent` / `after_model` | Validador o LLM juez |
| Acción irreversible | Tool | `HumanInTheLoopMiddleware` |
| Bucle o costo desbocado | Modelo y tools | `ModelCallLimitMiddleware`, `ToolCallLimitMiddleware` |
| Resultado de una tool con datos sensibles | Resultado de la tool | `PIIMiddleware(apply_to_tool_results=True)` |
| Instrucciones dentro de resultados de tools o documentos | `wrap_tool_call` / `before_model` | Tratar como dato, delimitar, mínimo privilegio y aprobación humana en tools con efectos. Ni una regex ni un juez la detectan de forma fiable. (criterio propio) |

## §2. Deterministas o basados en modelo

- **Deterministas**: regex, palabras clave, chequeos explícitos. Son rápidos, baratos y predecibles, pero se les
  escapan los matices. (LCG)
- **Basados en modelo**: un LLM o un clasificador. Entienden la semántica, pero son más lentos y caros. (LCG)
- Por eso primero va lo determinista, y el modelo solo para lo que no se puede expresar como regla.
- El ejemplo `SafetyGuardrailMiddleware` de LCG compara texto libre (`"UNSAFE" in content`), reemplaza el mensaje
  y sigue: **falla abierto**. Una respuesta vacía, una negativa del juez o un texto ambiguo pasan. Hay que pedir el
  veredicto con salida estructurada (enum) y tratar como UNSAFE todo lo que no sea SAFE, igual que un error o un
  timeout del juez. (criterio propio; salida estructurada: `agentes-llm:graph-engineering` §5)
- El juez recibe también el texto atacante: no es una defensa contra la inyección.
- Con `stream()`, un juez en `after_model`/`after_agent` solo reemplaza lo que ya se emitió: hay que guardar la
  salida en un buffer en la capa que emite hasta tener el veredicto. (criterio propio, misma lógica que la nota
  de PII de LCG hasta langchain 1.6.x)

## §3. LangChain: built-in

- **`PIIMiddleware`** (LCG, "PII detection"):
  - tipos: `email`, `credit_card` (validada con Luhn), `ip`, `mac_address`, `url`, o un detector propio (función o
    regex);
  - estrategias: `redact` (por defecto, deja `[REDACTED_<TIPO>]`), `mask`, `hash`, `block` (lanza excepción);
  - alcance: `apply_to_input=True` por defecto, `apply_to_output=False` y `apply_to_tool_results=False`.
  - Los detectores built-in no cubren nombres, teléfonos, documentos de identidad ni direcciones: hace falta un
    `detector` propio o NER.
  - Límite: hasta langchain 1.6.x lo que emite `stream()` no se redacta (LCG); desde 1.7.0 sí (redacta antes del
    estado, y el modelo deja de transmitir tokens), salvo argumentos de tool calls, razonamiento, trazas y
    `astream_events` v1/v2 (https://github.com/langchain-ai/docs/commit/895b41bced, 2026-12-19). El detalle por modo y por versión está en
    `agentes-llm:langgraph`. Con streaming, el único filtro completo está en la capa que emite; redactar antes del
    modelo solo protege al proveedor.
- **`HumanInTheLoopMiddleware`** (LCG, LCB):
  - se configura con `interrupt_on={tool: True | False | {allowed_decisions: [...]}}`; las decisiones posibles son
    `approve`, `edit`, `reject` y `respond`. `True` habilita las cuatro, y la doc pide no usar `respond` para negar
    tools con efectos: para lo irreversible, `allowed_decisions=["approve","edit","reject"]`.
    (https://docs.langchain.com/oss/python/langchain/human-in-the-loop)
  - `interrupt_mode="per_call"` (langchain ≥1.4.6) cambia el formato del resume a `{interrupt_id: {...}}`;
  - requiere checkpointer (persistente en producción, no `InMemorySaver`) y `thread_id`;
  - se reanuda con `Command(resume={"decisions": [...]})`.
- **`ModelCallLimitMiddleware`**: `thread_limit` (requiere checkpointer), `run_limit`, y
  `exit_behavior="end"` (por defecto) o `"error"`. Sin límites fijados no limita nada. (LCB)
- **`ToolCallLimitMiddleware`**: `tool_name` (sin nombre aplica a todas), `thread_limit`, `run_limit`, y
  `exit_behavior="continue"` (por defecto), `"error"` o `"end"`. `"end"` solo sirve con una única tool: si hay
  otras pendientes, lanza `NotImplementedError`. Hay que fijar al menos un límite. Con `continue` la corrida sigue:
  combinarlo con `ModelCallLimitMiddleware`. (LCB)
- Relacionados:
  - `ModelRefusalMiddleware` (langchain ≥1.4.9) lanza `ModelRefusalError` ante un bloque `refusal`. No detecta
    negativas en texto plano, y con streaming el texto previo ya llegó al cliente.
  - `ToolErrorMiddleware` (langchain ≥1.3.14), con `on_error`. (LCB)

## §4. Middleware propio

- Por clase (`AgentMiddleware`) o con decoradores (`@before_agent`, `@after_agent`, `@before_model`,
  `@after_model`, `@wrap_model_call`, `@wrap_tool_call`). (LCC)
- Para cortar, devolver `{"messages": [...], "jump_to": "end"}`; se declara con `can_jump_to=["end"]` en el
  decorador o con `@hook_config(...)` en la clase. Los destinos posibles son `end`, `tools` y `model`. Devolver
  `None` sigue la ejecución. (LCG; LCC, "Agent jumps")
- Orden: los `before_*` van de 1 a N, los `after_*` de N a 1, y el primer `wrap_*` envuelve a todos. (LCC,
  "Execution order")
- Estado propio con `state_schema`, p. ej. un contador de llamadas. (LCC)
- Bloquear una tool en `wrap_tool_call`: no llamar al `handler` y devolver un
  `ToolMessage(content=..., tool_call_id=request.tool_call["id"], status="error")`. La referencia de la API
  documenta que se puede cortar sin llamar al handler y que el retorno es `ToolMessage | Command`; `LLMToolEmulator`
  también corta sin llamar al handler (sin `status`). Usar `status="error"` es criterio propio. (https://reference.langchain.com/python/langchain/agents/middleware/types/AgentMiddleware/awrap_tool_call)
- Si un guardrail reemplaza o redacta un mensaje (también `PIIMiddleware`), el texto original queda en los
  checkpoints anteriores y en las trazas: el snapshot `values` previo al chequeo lo conserva (LCG, hasta langchain
  1.6.x; desde 1.7.0 `PIIMiddleware` ya redacta antes del estado, pero un guardrail propio sigue con este problema).
  Redactar antes de que entre al estado, o cifrar y purgar el checkpointer. (inferencia y criterio propio)

## §5. Guardrails AI

- **Qué es**: un framework de Python con Input/Output Guards. Se arma un `Guard` y se le suman validadores con
  `.use(...)`. Para salida estructurada, `Guard.for_pydantic(output_class=...)`. Tiene un modo servidor
  (`guardrails start`, Flask) y recomienda Gunicorn en Docker. (GA, README)
- **Acciones `on_fail`** (código de v0.11.0, `guardrails/types/on_fail.py`):

| Acción | Qué hace |
|---|---|
| `exception` | Lanza `ValidationError` |
| `fix` | Aplica un arreglo estático |
| `filter` | Descarta los valores inválidos |
| `refrain` | No responde y devuelve vacío |
| `noop` | No hace nada; la falla queda en el historial del Guard. Falla abierto |
| `reask` | Vuelve a preguntar al LLM |
| `fix_reask` | Arregla, valida y, si falla, vuelve a preguntar |
| `custom` | Llama a una función propia |

- **Validadores**: desde la deprecación del CLI del Hub, se instalan como paquetes de PyPI, p. ej.
  `pip install guardrails-ai-detect-pii`, y se importan como `guardrails_ai.<nombre>`. El corte del CLI, del
  registro privado y de la inferencia remota alojada fue el 2026-08-25. HUB_UPDATE.md decía que 50 de 64
  validadores ya estaban en PyPI. (GA, HUB_UPDATE.md; release v0.11.0) Como el patrón de nombre es predecible y
  faltaban 14, alguien podría registrar esos nombres antes: antes de instalar, verificar que el
  Owner en PyPI sea la organización `guardrails` (https://pypi.org/org/guardrails/, nombre visible "Guardrails AI",
  2026-12-22). `guardrails-ai` es el nombre del paquete, no del publicador.
- **Inferencia remota**: `detect_pii`, `toxic_language`, `competitor_check` y `nsfw_text` podían correr en
  servidores del proveedor. Para no mandar datos afuera, usar `use_local=True` o `validation_endpoint=` propio.
  (GA, HUB_UPDATE.md) Con un endpoint propio, `_hub_inference_request` manda el token de `~/.guardrailsrc` como
  `Authorization: Bearer`: borrarlo (`guardrails configure --clear-token`), usar solo HTTPS y poner timeout del
  lado del servidor. (GA, `validator_base.py` v0.11.0)
- **Supply chain**: la 0.10.1 publicada en PyPI el 2026-05-11 traía código malicioso (CVE-2026-45758,
  GHSA-xmpw-2vmm-p4p6, CVSS 9.6). El origen fue un token de un empleado comprometido y tokens de despliegue
  extraídos de artefactos de GitHub Actions. (GA, SECURITY_ADVISORY.md)
  - El advisory recomienda 0.10.0 y no menciona 0.10.2 ni 0.11.0. La 0.10.1 ya no figura en el historial de PyPI.
    0.10.2 y 0.11.0 tienen attestation de PyPI desde `guardrails-ai/guardrails` (workflow `release_version.yml`, sin
    environment protegido); 0.10.0 no tiene. La attestation prueba el origen, no que el código sea seguro: el
    ataque usó un token robado para lanzar Actions en 30 repos (SECURITY_ADVISORY.md). Fijar el hash, revisar el
    diff antes de subir y bloquear la 0.10.1 en espejos o cachés internos.
  - Si se instaló 0.10.1: desinstalar, rotar todas las credenciales accesibles desde esa máquina y auditar las
    cuentas.
  - Cada validador es un paquete de terceros que ejecuta código al importarse: revisar el autor y fijar versión y
    hash.
- **Telemetría**: `enable_metrics` viene en `True` por defecto y se lee de `~/.guardrailsrc` (formato
  `clave=valor`; `no_metrics` es la clave vieja). Se apaga con `guardrails configure --disable-metrics` o
  `enable_metrics=false`; no hay variable de entorno. Los spans van a un endpoint fijo del proveedor con metadatos
  (id del guard y del usuario, validador, resultado, `llm_api`) y, desde el CLI, datos del host (SO, CPU, versión
  de Python), nunca con el texto. Las trazas OpenTelemetry propias van solo al
  destino configurado, pero **llevan el texto**: el prompt, el valor validado y la salida
  (`telemetry/guard_tracing.py`, `validator_tracing.py`). Con PII, no exportarlas (`settings.disable_tracing=True`
  o sin TracerProvider) o redactar antes del Guard. (GA, código de v0.11.0: `classes/rc.py`, CLI configure,
  `hub_telemetry_utils.py`, `settings.py`)
- `guardrails configure` también activa la inferencia remota si se aceptan los defaults. Un validador sin
  `use_local` explícito toma ese default, y la llamada remota no tiene timeout en el código. Tras el corte,
  `hub.api.guardrailsai.com` está apagado: un validador remoto por default puede colgarse o fallar. Pasar `use_local=True`
  siempre. (GA, `validator_base.py` v0.11.0)
- La documentación en guardrailsai.com/docs devolvió 404 el 2026-12-12. `docs.guardrail.ai` es **otro
  producto** (monitoreo de seguridad blockchain): no es la doc de Guardrails AI.

## §6. Archivos de reglas (GUARDRAILS.md)

- guardrails.md propone un archivo `GUARDRAILS.md` en la raíz del repo, que el agente lee al empezar cada iteración
  y al que solo se le agregan reglas. Cada regla ("Sign") tiene Trigger, Instruction, Reason y Provenance. (GMD,
  "Protocol" y "Signs")
- **No es imposición**: el mismo sitio lo describe como aprendizaje en contexto mediante un archivo persistente.
  La aprobación, el bloqueo y el registro de reglas nuevas dependen del código propio. (GMD, "Related protocols" e
  "Implementation")
- Lo útil del sitio:
  - empezar con 3 a 5 reglas escritas a mano;
  - escribirlas concretas, con disparador e instrucción deterministas;
  - pedir un plan y una aprobación antes de operaciones destructivas;
  - rotar el contexto tras errores repetidos;
  - limitar las llamadas a tools.
  (GMD, "Patterns" y "Implementation")
- Riesgo: la configuración de ejemplo de GMD trae `"auto_append": true`, y sus bloques piden tratar las reglas como
  inmutables. Seguido al pie de la letra, un texto inyectado se vuelve regla persistente e "inmutable". **Nunca
  auto_append**: cada regla nueva la aprueba un humano antes de entrar al archivo. (GMD; criterio propio)
- El Pattern 1 de GMD (plan antes de lo destructivo) es una instrucción en el prompt: la aprobación impuesta va en
  código (§3).
- En Claude Code, las reglas van en CLAUDE.md o en rules, pero lo que se impone se hace con hooks, permisos y
  sandbox: ver `trabajo-con-agentes:buenas-practicas-claude-code`. Las cifras de los casos de estudio de GMD no
  tienen fuente.

## §7. Pruebas y operación

- Cada guardrail se prueba con un set de casos que deben pasar y casos que deben bloquearse, y se miden falsos
  positivos y falsos negativos. (GMD, FAQ: medir errores repetidos e intervención humana; criterio propio)
- Hay que registrar qué regla disparó, la acción tomada y un identificador, nunca el contenido bloqueado ni la
  PII. (política propia)
- Cada guardrail basado en modelo suma latencia y costo por llamada: hay que medirlo y ponerle timeout. (LCG;
  política propia)
- Si un validador o un clasificador no responde, el diseño debe fallar cerrado en lo crítico y abierto solo en lo
  cosmético. (criterio propio)
