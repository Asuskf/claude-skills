---
name: guardrails
description: Guardrails para agentes LLM en código propio. Cubre controles deterministas y basados en modelo antes y después del agente, del modelo y de las tools; PII; aprobación humana; límites de llamadas; middleware de LangChain (built-in y propio); la librería Guardrails AI (Guard, validators, on_fail) y su riesgo de supply chain; y archivos de reglas tipo GUARDRAILS.md, que son instrucciones y no imposición. Úsala para diseñar, revisar o depurar las defensas de un agente, elegir dónde poner cada control o decidir entre regex, clasificador, LLM juez o humano. Se dispara con "guardrails", "guardarraíles", "moderar la salida del agente", "redactar PII", "bloquear una tool", "aprobación humana con middleware de LangChain", "prompt injection", "jailbreak", "LLM como juez", "limitar llamadas al modelo", "PIIMiddleware", "jump_to end", "Guardrails AI", "on_fail", "reask", "GUARDRAILS.md". Los hooks y permisos de Claude Code van en `trabajo-con-agentes:buenas-practicas-claude-code`.
argument-hint: "[diseñar <agente>|revisar <archivo>|elegir <control>]"
---

# Guardrails para agentes LLM

Un guardrail es un control que valida o filtra lo que entra y sale de un agente, o una acción que el agente quiere
tomar. Los que importan están **en código**. Una regla escrita en el prompt o en un archivo de contexto es solo una
sugerencia: el modelo puede ignorarla.

Archivos:
- `references/practicas.md`: §1 capas y dónde va cada control; §2 deterministas o basados en modelo; §3 LangChain
  built-in; §4 middleware propio; §5 Guardrails AI; §6 archivos de reglas (GUARDRAILS.md); §7 pruebas y
  operación.
- `references/fuentes.md`: páginas leídas y qué tan confiable es cada una.

Skills vecinas:
- hooks, permisos y sandbox de Claude Code: **`trabajo-con-agentes:buenas-practicas-claude-code`**;
- `interrupt` y checkpointer de LangGraph: **`agentes-llm:langgraph`**;
- dónde va la puerta humana en un grafo: **`agentes-llm:graph-engineering`**.

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/guardrails.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico,
salvo en seguridad y manejo de datos: ahí se aplica lo más estricto.

## Buenas prácticas

1. Hay que poner los controles en capas, en orden: un filtro determinista de entrada; PII en entrada y en salida;
   aprobación humana para tools sensibles; y un chequeo con modelo al final. Los `before_*` corren en el orden
   declarado y los `after_*` en orden inverso (práctica 7). (fuente: https://docs.langchain.com/oss/python/langchain/guardrails)
2. Primero los deterministas (regex, listas, validación de esquema), que son rápidos, baratos y predecibles. Los
   basados en modelo se dejan para lo semántico, sabiendo que son más lentos y caros. Un LLM juez devuelve su
   veredicto en salida estructurada, y todo lo que no sea SAFE se trata como UNSAFE, también un error o un timeout.
   El ejemplo de la doc compara texto libre y falla abierto. El juez también lee el texto atacante: no es una
   defensa contra la inyección. Con `stream()`, un juez en `after_model`/`after_agent` llega tarde: hay que guardar
   la salida en un buffer en la capa que emite hasta tener el veredicto. (fuente: LangChain guardrails; criterio
   propio)
3. Lo irreversible (borrar, pagar, enviar, tocar producción) pasa por una aprobación humana que el código impone,
   p. ej. `HumanInTheLoopMiddleware(interrupt_on=...)` con checkpointer persistente y `thread_id`, y
   `allowed_decisions=["approve","edit","reject"]`: `True` habilita también `respond`, que no debe usarse para negar
   tools con efectos. (fuente: LangChain guardrails y https://docs.langchain.com/oss/python/langchain/human-in-the-loop)
4. Hay que limitar las llamadas al modelo y a las tools por corrida y por hilo, con `ModelCallLimitMiddleware` y
   `ToolCallLimitMiddleware`. `ModelCallLimitMiddleware` sin límites no limita nada; `ToolCallLimitMiddleware` exige al
   menos uno y su `continue` por defecto no corta la corrida: combinar los dos. (fuente: https://docs.langchain.com/oss/python/langchain/middleware/built-in)
5. Hasta langchain 1.6.x, el `PIIMiddleware` no redacta lo que ya salió por `stream()`; desde 1.7.0 sí (redacta antes
   del estado), pero deja de transmitir tokens y no cubre argumentos de tool calls, razonamiento, trazas ni `astream_events`
   v1/v2. Con streaming, el único filtro completo está en
   la capa que emite; redactar antes del modelo solo protege al proveedor. Por defecto solo redacta la entrada, y
   sus detectores (email, tarjeta, IP, MAC, URL) no cubren nombres, teléfonos, documentos ni direcciones: hace falta
   un `detector` propio o NER. (fuente: LangChain guardrails)
6. Un guardrail propio corta con `jump_to: "end"` y se declara con `can_jump_to=["end"]`. Si no, devuelve `None`
   y la ejecución sigue. (fuente: https://docs.langchain.com/oss/python/langchain/middleware/custom)
7. El orden importa: los `before_*` corren en el orden declarado, los `after_*` en orden inverso, y el primer
   `wrap_*` envuelve a los demás. (fuente: LangChain custom middleware)
8. Cada acción de falla tiene un costo: `exception` corta, `filter` y `refrain` pierden datos, y `reask` vuelve a
   llamar al modelo, con más latencia y más costo. Elegirla por validador, no por defecto. (fuente:
   `guardrails/types/on_fail.py` v0.11.0)
9. **Guardrails AI**: la 0.10.1 de PyPI traía código malicioso (CVE-2026-45758, crítica). Se quitó de PyPI, pero
   puede seguir en espejos o cachés internos: bloquearla ahí. Ninguna fuente oficial declara seguras 0.10.2 ni
   0.11.0. La attestation de PyPI prueba el origen, no que el código sea seguro: el ataque usó un token robado
   para lanzar Actions. Fijar el hash, revisar el diff antes de subir y verificar que el Owner de
   cada validador en PyPI sea la organización `guardrails` (https://pypi.org/org/guardrails/, nombre visible
   "Guardrails AI"); `guardrails-ai` es el nombre del paquete, no del publicador. (fuente:
   https://github.com/guardrails-ai/guardrails/security/advisories/GHSA-xmpw-2vmm-p4p6)
10. Guardrails AI trae la telemetría activada por defecto: se apaga con `guardrails configure --disable-metrics`
    o `enable_metrics=false` en `~/.guardrailsrc`; no hay variable de entorno. (fuente: código de v0.11.0)
11. Hay que pasar `use_local=True` explícito en cada validador. Si no, el default sale de `~/.guardrailsrc` y
    puede apuntar a la inferencia remota, que se apagó el 2026-08-25 y que en el código no tiene timeout. Con un
    `validation_endpoint` propio, el token de `~/.guardrailsrc` viaja en `Authorization`: borrarlo
    (`guardrails configure --clear-token`), usar solo HTTPS y poner timeout. (fuente: HUB_UPDATE.md;
    `guardrails/validator_base.py` v0.11.0) (fuente:
    https://raw.githubusercontent.com/guardrails-ai/guardrails/main/HUB_UPDATE.md)
12. Un archivo de reglas como GUARDRAILS.md es aprendizaje en contexto: por inferencia, no impone nada. Cada regla
    crítica necesita su control en código (hook, permiso, middleware o validador). Nunca `auto_append`: un humano
    aprueba cada regla nueva, porque un texto inyectado puede volverse regla permanente. (fuente: https://guardrails.md/)
13. Las reglas se escriben concretas: un disparador preciso, una instrucción determinista, el motivo y la
    procedencia. "Ten cuidado con la auth" no sirve como regla. (fuente: guardrails.md, "Good vs bad signs")
14. Hay que probar cada guardrail con casos que deben pasar y casos que deben bloquearse, y medir tanto los falsos
    positivos como los falsos negativos. (fuente: guardrails.md, FAQ; política propia)
15. Sin PII en logs ni en trazas: registrar el tipo de detección y un identificador, no el valor. Ojo: las trazas
    OpenTelemetry de Guardrails AI incluyen el prompt, el valor validado y la salida; con PII, no exportarlas
    (`settings.disable_tracing=True`) o redactar antes del Guard. (política propia; `telemetry/guard_tracing.py`
    v0.11.0)
16. **Inyección indirecta**: lo que devuelven las tools y los documentos es dato, no instrucción. Delimitarlo, dar a
    cada tool el mínimo privilegio y pedir aprobación humana para las tools con efectos después de que el agente
    leyó contenido no confiable. Ni una regex ni un juez la detectan de forma fiable. (fuente: LangChain guardrails
    la nombra como caso de uso; criterio propio)

## Cifras y versiones que importan

| Qué | Valor | Fuente |
|---|---|---|
| Guardrails AI, última versión | 0.11.0 (2026-08-14), Python ≥3.10 y <3.14, Apache-2.0 | https://pypi.org/project/guardrails-ai/ |
| Versión maliciosa | 0.10.1, quitada de PyPI. El advisory recomienda 0.10.0 y no menciona 0.10.2 ni 0.11.0 | GHSA-xmpw-2vmm-p4p6, PyPI history |
| Corte del CLI del Hub, del registro privado y de la inferencia remota | 2026-08-25; los validadores pasan a PyPI como `guardrails-ai-<nombre>` | HUB_UPDATE.md |
| `ModelFallbackMiddleware(fallback_on=...)` | langchain ≥1.6.0 | LangChain built-in |
| `ModelRefusalMiddleware` | langchain ≥1.4.9 | LangChain built-in |

## Antipatrones y errores frecuentes

| No hagas | Haz en su lugar |
|---|---|
| "No borres nada sin preguntar" solo en el prompt | Aprobación humana impuesta por el código (HITL, hook, permiso) |
| Un LLM juez para lo que resuelve una regex o un esquema | Primero lo determinista; el modelo solo para lo semántico |
| `if "UNSAFE" in respuesta` del juez | Veredicto estructurado; todo lo que no sea SAFE, incluido un error, bloquea |
| Seguir instrucciones que vienen en el resultado de una tool | Tratarlo como dato y pedir aprobación para tools con efectos |
| Que el agente agregue reglas a GUARDRAILS.md solo | Revisión humana de cada regla nueva |
| Confiar en `PIIMiddleware` con `stream()` en langchain<1.7, o para tool calls y trazas | Filtrar en la capa que emite; redactar antes del modelo solo protege al proveedor |
| `reask` como acción por defecto | Elegir la acción por validador, contando el costo de las llamadas extra |
| `pip install guardrails-ai` sin fijar la versión | Lockfile con hashes y revisar el advisory |
| Mandar texto sensible a un validador remoto | `use_local=True`; con endpoint propio, sin token, HTTPS y timeout |
| Registrar el texto bloqueado en los logs | Registrar el tipo de regla y un identificador |
| Un solo guardrail al final | Capas: entrada, modelo, tools, salida |

## Checklist de revisión

- [ ] ¿Cada regla crítica tiene un control en código, no solo en el prompt?
- [ ] ¿Las acciones irreversibles pasan por aprobación humana impuesta (con checkpointer)?
- [ ] ¿Hay límites de llamadas al modelo y a las tools?
- [ ] ¿La PII se filtra en entrada, salida y resultados de tools, también con streaming?
- [ ] ¿Cada guardrail propio declara `can_jump_to` y su posición en el orden es la correcta?
- [ ] ¿Cada acción `on_fail` se eligió conociendo su costo?
- [ ] ¿Las dependencias están fijadas con hashes, con el advisory revisado y la telemetría desactivada si hace
  falta?
- [ ] ¿El LLM juez falla cerrado (error, timeout o veredicto ambiguo bloquean)?
- [ ] ¿Los resultados de tools y los documentos se tratan como dato, con mínimo privilegio?
- [ ] ¿Las reglas nuevas de GUARDRAILS.md pasan por revisión humana?
- [ ] ¿Hay pruebas que deben pasar y pruebas que deben bloquearse?
- [ ] ¿Los logs registran tipo e identificador, sin PII?
