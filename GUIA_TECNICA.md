# OpenClaw — Guía técnica de implementación (curso en tres partes)

> English version: [`TECHNICAL_GUIDE.md`](./TECHNICAL_GUIDE.md)

> Referencia para copiar y pegar al construir cada pieza. Complementa a [`GUIA_PRESENTACION.md`](./GUIA_PRESENTACION.md)
> (el hilo narrativo) con el **cómo**. Todos los artefactos ejecutables están en [`examples/`](./examples/);
> [`docs/`](./docs/) es material de referencia de una instalación real. Volúmenes hermanos, misma estructura y misma
> numeración de secciones:
> [Claude Code](https://github.com/olonok69/claude_code_ml_engineer/blob/master/GUIA_TECNICA.md) ·
> [Cursor](https://github.com/olonok69/cursor_code_ml_engineer/blob/main/GUIA_TECNICA.md) ·
> [Pi](https://github.com/olonok69/pi_code_ml_engineer/blob/main/GUIA_TECNICA.md) ·
> [GitHub Copilot](https://github.com/olonok69/copilot_code_ml_engineer/blob/main/GUIA_TECNICA.md) ·
> [Codex CLI](https://github.com/olonok69/codex_code_ml_engineer/blob/main/GUIA_TECNICA.md).
>
> **Nota de verificación:** cada afirmación sobre OpenClaw se comprobó el **10 de diciembre de 2026** con **OpenClaw
> 2026.12.7** (`npm i -g openclaw`, Node 24), la documentación incluida en el repositorio `openclaw/openclaw` y su
> código. Notas de investigación:
> [`docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](./docs/research/OPENCLAW_FINDINGS_2026-12-10.md). Marcas:
> **[TESTED]** = ejecutado en local con un directorio de estado aislado, sin llamar al modelo y sin Gateway en marcha
> (`exec-policy show`, `skills check`, `config validate`, `plugins inspect`, `worktrees create`, `mcp set`) ·
> **[docs]** · **[source]** · **UNTESTED** = requiere un proveedor de modelos, un Gateway en marcha o un canal ·
> **NOT DOCUMENTED**. OpenClaw publica versiones fechadas (con betas el mismo día): conviene volver a comprobarlo
> antes de reutilizarlo.

## Índice

**Parte 1 — OpenClaw**

1. [Instalación, configuración inicial y superficies](#1-instalación-y-cli)
2. [El workspace y la memoria](#2-memoria)
3. [Permisos: modos de exec, allowlists, sandbox](#3-permisos)
4. [Órdenes permanentes y sesiones](#4-sesiones)
5. [Ventana de contexto y la puerta del plan](#5-ventana-de-contexto)
6. [Modelos y coste](#6-modelos-y-coste)
7. [MCP](#7-mcp)
8. [Skills y plugins](#8-skills-y-plugins)
9. [Subagentes, arneses por ACP, worktrees](#9-subagentes)
10. [Hooks de plugin](#10-hooks)
11. [Automatizaciones y CI](#11-automatización)

**Parte 2 — La metodología**

12. [El flujo y el ejemplo real](#12-metodología)
13. [Las herramientas: CodeGraph, Serena, GSD](#13-las-herramientas-del-método)
14. [Transferir la metodología (de Claude Code a OpenClaw)](#14-transferir-la-metodología)
15. [Sincronización de máquinas (tarball + S3)](#15-sincronización-de-máquinas)

**Parte 3 — El grafo de conocimiento de tickets (graphify)**

16. [Grafo de conocimiento de tickets](#16-grafo-de-conocimiento-de-tickets)

**Apéndice**

- [A. Tabla de equivalencias](#a-tabla-de-equivalencias)
- [B. Lista de trampas](#b-lista-de-trampas)
- [C. Fuentes](#c-fuentes)

---

# PARTE 1 — OpenClaw

Qué es OpenClaw, en un párrafo: un **Gateway personal de agentes**, autoalojado y de código abierto
(`github.com/openclaw/openclaw`, npm `openclaw`). Un único proceso siempre encendido gestiona canales de chat (Slack,
Telegram, WhatsApp, Matrix…), sesiones, un planificador, memoria y herramientas, y ejecuta agentes encima. No es ante
todo una CLI de programación: para el código usa sus propias herramientas (`exec`, herramientas de ficheros, worktrees
de git gestionados) o maneja los arneses de programación de los otros volúmenes (Claude Code, Codex) por ACP. Eso
cambia la forma del porte: el agente que necesita las puertas es un orquestador que puede despertarlo una tarea
programada o un mensaje de chat, así que la metodología se convierte en **órdenes permanentes** para ese agente, y su
regla más importante (la persona es dueña de todo lo externo) se convierte en un **hook de plugin**.

## 1. Instalación y CLI

```bash
node --version                 # 24.16+ o 26.1+; con Node 22 funciona con un aviso de SQLite   [TESTED]
npm i -g openclaw
openclaw --version             # OpenClaw 2026.12.7 (717efdc)                                   [TESTED]
openclaw setup --baseline      # carpetas de configuración, workspace y sesiones               [TESTED]
openclaw onboard               # guiado: proveedor de modelos, canales, demonio (requiere credenciales)
```

### Perfiles aislados

`--profile <nombre>` (o `--dev`) guarda el estado en `~/.openclaw-<nombre>`; `OPENCLAW_STATE_DIR` hace lo mismo en
scripts. Todas las demos de este curso se ejecutan en un perfil, nunca en el agente real. Detalle:
[`examples/setup/`](./examples/setup/).

### Superficies

| Superficie | Comando | Para |
|---|---|---|
| Control UI | `openclaw dashboard` | tú, en el navegador |
| Terminal | `openclaw tui`, `openclaw chat` | tú, en un terminal |
| Un turno | `openclaw agent -m "…"` (`--local` lo ejecuta embebido) | scripts |
| CI | `openclaw agent exec` | pipelines; sigue inyectando `AGENTS.md` |
| Canales | Slack, Telegram, WhatsApp, Matrix… | otras personas |
| Planificador | `openclaw automations` (alias `cron`) | el tiempo |

### Configuración

Un único fichero, `<state-dir>/openclaw.json` (JSON5; por defecto `~/.openclaw/openclaw.json`):

```bash
openclaw config get agents.defaults.workspace
openclaw config set tools.exec.mode ask
openclaw config validate          # "Config valid"   [TESTED]
openclaw gateway restart          # los cambios se aplican al reiniciar
openclaw security audit           # revisión de configuraciones peligrosas
```

`openclaw migrate <proveedor>` importa el estado de otro sistema de agentes; la Control UI importa la memoria de
Claude Code y de Codex en `memory/imports/` [docs].

## 2. Memoria

### El workspace — qué inyecta OpenClaw

El workspace (`~/.openclaw/workspace`) es la casa del agente y su directorio de trabajo por defecto, **no un sandbox**
[docs]. Estos ficheros se inyectan en cada sesión del agente, incluidas las ejecuciones programadas:

```
AGENTS.md      reglas de operación         -> órdenes permanentes (§4)
SOUL.md        personalidad, tono          -> solo tono, nunca una regla
USER.md        quién es la persona
IDENTITY.md    el nombre del agente
MEMORY.md      memoria curada a largo plazo -> recuerdo, no el registro
BOOTSTRAP.md   ritual de la primera ejecución
BOOT.md        se ejecuta al arrancar el Gateway (hook boot-md)
```

Los ficheros de subcarpetas **no** se inyectan [docs]. Una sesión que trabaja en otra carpeta, como un worktree
gestionado de un repo de proyecto, añade **solo el `AGENTS.md` de ese repo** como contexto de proyecto, detrás de los
ficheros del propio agente [docs: `concepts/system-prompt.md`].

### Patrón de dos niveles (ver [`examples/workspace/`](./examples/workspace/))

- **`AGENTS.md` del workspace:** qué puede hacer el agente por su cuenta, qué necesita a una persona, cuándo parar
  (órdenes permanentes).
- **`AGENTS.md` del repo:** cómo trabajar en ese código (puertas, orden de herramientas, punteros a los registros).
- **Nivel 2, sin cambios:** `data/changes/**` bajo demanda.

Conviene guardar el workspace en un repo git **privado** (la documentación lo recomienda como copia de seguridad); la
configuración, los secretos y las sesiones se quedan en `~/.openclaw/`, fuera de él.

### Memoria

Notas diarias `memory/AAAA-MM-DD.md` más el `MEMORY.md` curado; el "dreaming" promociona recuerdos de corto plazo;
`openclaw memory search|index|forget|promote` [docs; TESTED: ayuda]. Un agente, una máquina, escrita por el modelo:
una capa de recuerdo. Las reglas van en `AGENTS.md`; las lecciones, a elementos de conocimiento (`$day end`,
`knowledge-capture --tool openclaw`). Detalle: [`examples/memory/`](./examples/memory/).

## 3. Permisos

Antes que nada, leer la política efectiva:

```bash
openclaw exec-policy show
# tras setup --baseline:            auto · full · no approval prompts · fallback deny      [TESTED]
openclaw config set tools.exec.mode ask
openclaw exec-policy show
# después:                          allowlist · ask on miss · fallback deny                [TESTED]
```

### Modos de exec

| `tools.exec.mode` | security / ask | Comportamiento |
|---|---|---|
| `deny` | deny / off | ningún comando en el host |
| `allowlist` | allowlist / off | solo ejecutables de la lista; el resto se deniega en silencio |
| `ask` | allowlist / on-miss | los de la lista se ejecutan; una persona aprueba el resto (**por defecto en el kit**) |
| `auto` | allowlist / on-miss | como `ask`, más un revisor automático para el resto (hosts de programación) |
| `full` | full / off | todo, sin preguntar (**por defecto en una instalación nueva**) |

Si no hay interfaz de aprobación disponible, la pregunta se resuelve con el valor de respaldo (`deny` por defecto); las
aprobaciones pueden endurecer `tools.exec`, nunca relajarlo [docs]. `tools.byProvider["proveedor/modelo"].exec.mode`
limita un solo modelo [docs].

### Lo que una allowlist no puede decir

Las entradas de la allowlist coinciden con el **ejecutable**, no con sus argumentos [docs: `cli/approvals.md`]:

```bash
openclaw approvals allowlist add "/usr/bin/git"     # permite git status... y git push
openclaw approvals get
```

"git sí, git push no" necesita por tanto un hook de plugin (§10).

### Sandbox

Desactivado por defecto. `agents.defaults.sandbox.mode`: `off` / `non-main` / `all`; `workspaceAccess`: `none` /
`ro` / `rw`; backends Docker, Podman, SSH, OpenShell [docs; claves TESTED con `config validate`]. El kit usa
`non-main`: las ejecuciones programadas, los subagentes y las sesiones de canal van en sandbox; la sesión principal se
queda en el host.

### Permisos de los arneses ACP

```bash
openclaw config set plugins.entries.acpx.config.permissionMode approve-reads
openclaw config set plugins.entries.acpx.config.nonInteractivePermissions fail
```

Las sesiones ACP no tienen TTY; `fail` termina la ejecución ante una petición de escritura en lugar de denegarla en
silencio. Las puertas propias del arnés (hooks de Claude Code, reglas y sandbox de Codex) siguen funcionando dentro.
Detalle: [`examples/permissions/`](./examples/permissions/).

## 4. Sesiones

### Órdenes permanentes

El centro de la metodología en este volumen [docs: `automation/standing-orders.md`]. Un programa en el `AGENTS.md`
del workspace, con cuatro campos:

```markdown
## Program: ticket work

**Authority:** history first ($kg), status first (git, read-only gh), then a written plan ($methodology-plan).
**Trigger:** a human request only. Never pick a ticket on your own.
**Approval gate:** the plan. Implement only after the human agrees, in a managed worktree or a coding harness over ACP.
**Escalation:** a weakened test, a failing canary, or a change outside the agreed plan -> stop and ask.
```

El kit ([`examples/workspace/AGENTS.md`](./examples/workspace/AGENTS.md)) tiene cuatro programas: inicio del día,
trabajo de ticket, fin del día y refresco del grafo de conocimiento (solo el publicador), además de reglas de
delegación, el orden de herramientas y una lista de "qué NO hacer". Todos dicen lo mismo sobre las acciones externas:
la persona es dueña del push, la PR, el merge, la release, el despliegue y los mensajes.

### Tipos de sesión

| Tipo | De dónde sale |
|---|---|
| main | tú, en el host |
| sesiones de canal | una por conversación en un canal |
| isolated | una ejecución programada con `--session isolated` |
| subagente | `sessions_spawn` (§9) |
| ACP | un arnés de programación lanzado por OpenClaw (§9) |

La sesión no es el registro: el plan, la evidencia y el traspaso van a `data/changes/`, donde los encuentra el
siguiente agente (o la siguiente persona).

## 5. Ventana de contexto

Cada turno lleva los ficheros de arranque del workspace, el nombre y la descripción de las skills elegibles, las listas
de herramientas MCP y la conversación. Los ficheros de arranque viajan en **todos** los turnos de todas las sesiones,
también en las programadas: `AGENTS.md` y `MEMORY.md` cortos, hechos de punteros. Para ejecuciones programadas
baratas: `--light-context` en la automatización [TESTED: ayuda]. `agents.defaults.contextInjection: "never"` quita la
inyección del workspace en el runtime embebido [docs]; entonces tampoco se aplican las órdenes permanentes.

### La puerta del plan (sin modo plan)

OpenClaw no tiene modo plan. La puerta se construye con tres piezas:

1. La **orden permanente "ticket work"** se detiene tras el plan.
2. **`$methodology-plan`** escribe `data/changes/<id>/PLAN.md`; la persona lo lee y dice que sí, con palabras (una
   reacción en un canal no es una revisión de plan).
3. Un **worktree gestionado** mantiene la implementación en su propia rama:

```bash
openclaw worktrees create /ruta/al/repo --name tkt-123     # rama openclaw/tkt-123   [TESTED]
```

## 6. Modelos y coste

El proveedor de modelos se configura en el onboarding (no se ha ejecutado aquí). Para la metodología importan tres
palancas:

- `agents.defaults.subagents.model`: un modelo más barato para los subagentes de solo lectura [docs].
- `openclaw automations create --model <proveedor/modelo>`: un modelo más barato para las rutinas [TESTED: ayuda].
- `tools.byProvider["proveedor/modelo"].exec.mode`: un techo de exec más estricto para un modelo más débil [docs].

El coste se concentra donde en todos los volúmenes: averiguar hechos es barato (etapas 1–4 y 9), la inferencia cara
está en 5–7. Un Gateway que funciona todo el día añade una línea: cada ejecución programada consume tokens;
`--light-context` y un modelo más barato las mantienen pequeñas.

## 7. MCP

```bash
openclaw mcp set context7 '{"command":"npx","args":["-y","@upstash/context7-mcp"]}'   # [TESTED]
openclaw mcp list                                                                     # [TESTED]
openclaw mcp show context7
openclaw gateway restart
```

Los servidores viven en `mcp.servers` dentro de `openclaw.json`; los HTTP usan `{"url": "…", "transport":
"streamable-http"}` [docs]. Rutas absolutas, que hay que volver a fijar en cada máquina.
[`examples/mcp/mcp-servers.sh`](./examples/mcp/mcp-servers.sh) registra CodeGraph, Serena, Context7 y Playwright.

En sentido contrario: `openclaw mcp serve` expone las conversaciones de OpenClaw a un cliente MCP externo (Claude
Code, Codex) [docs]; `openclaw attach` conecta Claude Code a una sesión del Gateway con herramientas MCP acotadas
[TESTED: ayuda].

## 8. Skills y plugins

### Skills — el estándar Agent Skills, más requisitos

El mismo `SKILL.md` que en los otros volúmenes: `name` y `description` obligatorios, las claves desconocidas se toleran
(incluida nuestra línea `version:`) [TESTED]. Precedencia (de mayor a menor) [docs: `tools/skills.md`]:

```
<workspace>/skills > <workspace>/.agents/skills > ~/.agents/skills > <state-dir>/skills
  > workshop > incluidas > skills.load.extraDirs (+ skills de plugins)
```

Se invocan con `$nombre` (hasta ocho por mensaje) o `/nombre`; el modelo también elige una skill por su descripción.
Requisitos con `metadata.openclaw.requires` (`bins`, `anyBins`, `env`, `config`), `os`, `always`:

```yaml
metadata: {"openclaw": {"requires": {"bins": ["npm", "curl"]}}}
```

Una skill a la que le falta un requisito aparece en "Missing requirements" y **el modelo no la ve** [TESTED]. Las
`skills/` de este repo se cargan con `extraDirs`:

```bash
openclaw config set skills.load.extraDirs '["/ruta/abs/openclaw_code_ml_engineer/skills"]' --strict-json
openclaw skills check     # audit, audit-python, deploy-staging, kg -> Ready and visible to model   [TESTED]
```

Una skill con el mismo nombre más arriba en la precedencia tapa a la copia de `extraDirs`; `skills check` lo avisa
[TESTED].

### Plugins

Los plugins nativos se ejecutan dentro del proceso del Gateway y añaden herramientas, canales, skills y hooks. Las
instalaciones locales necesitan `--force --accept-capabilities` [TESTED]. El plugin del curso es `git-gate` (§10).
Detalle: [`examples/skills-plugins/`](./examples/skills-plugins/).

## 9. Subagentes

### Subagentes (`sessions_spawn`)

Sesión propia, contexto propio, tokens propios; el resultado se anuncia a quien lo pidió; sin herramientas de sesión
ni de mensajes por defecto; `context: "fork"` cuando el hijo necesita la transcripción [docs: `tools/subagents.md`].

```json5
agents: { defaults: { subagents: { maxConcurrent: 4, model: "<proveedor>/<modelo-barato>" } } }
```

`maxConcurrent` aceptado por `config validate` [TESTED]. Uso en la metodología: exploración de solo lectura y el paso
de extracción de `$kg-refresh`.

### Arneses de programación por ACP

```text
/acp spawn claude --bind here
/acp spawn codex --bind here
```

o `sessions_spawn({ runtime: "acp" })`; requiere `openclaw plugins install npm:@openclaw/acpx` [docs]. También el plugin
nativo de Codex (`/codex bind`, `/codex threads`). El arnés lee su propio fichero de proyecto y mantiene sus propias
puertas: dos capas, la de OpenClaw por fuera y la del arnés por dentro. UNTESTED en directo en este volumen.

### Worktrees gestionados

```bash
openclaw worktrees create /ruta/al/repo --name tkt-123   # [TESTED]
#   rama openclaw/tkt-123, ruta <state-dir>/worktrees/<huella-del-repo>/tkt-123
openclaw worktrees list
openclaw worktrees remove <id>                            # también: restore, gc
```

| | Subagente | Worktree + arnés |
|---|---|---|
| Contexto | sesión propia; resultado anunciado | checkout y rama propios |
| Para qué | explorar, revisar, extracción del grafo | implementar un plan acordado |
| Limpieza | termina con la tarea | `worktrees remove` / `gc` |

Detalle: [`examples/delegation/`](./examples/delegation/).

## 10. Hooks

Dos tipos [docs: `automation/hooks.md`]. Los **hooks internos** (`HOOK.md` + handler) reaccionan a eventos y no pueden
bloquear; incluidos: `boot-md`, `bootstrap-extra-files`, `command-logger`, `compaction-notifier`, `session-memory`
(`openclaw hooks list` → 5/5 listos [TESTED]). Los **hooks de plugin** sí pueden bloquear:

```js
// examples/plugins/git-gate/index.mjs
api.on("before_tool_call", (event, ctx) => {
  try {
    const reason = check(event.toolName, event.params, event.toolKind ?? ctx?.toolKind);
    return reason ? { block: true, blockReason: reason } : undefined;
  } catch (err) {
    return { block: true, blockReason: `Blocked by policy: git-gate error (${err})` };   // falla cerrado
  }
});
```

`guard.mjs` es la política pura (sin imports de OpenClaw): `exec`/`bash` → `params.command`, falla cerrado si falta;
`process` (write, paste, send-keys en una shell en marcha) y el `exec` del Code Mode (`toolKind: "code_mode_exec"`) →
todas las cadenas de `params`. Bloquea: `git … push`, `gh pr create|merge|close|edit|review|comment|ready`,
`gh release`, `gh repo create|delete|edit|rename`, `gh api` con métodos que modifican, `git merge origin/…`.

```bash
cd examples/plugins/git-gate && node --test                         # 7 en verde, incluido un canario de respuesta conocida   [TESTED]
openclaw plugins install --link --force --accept-capabilities "$PWD"
openclaw plugins inspect git-gate --runtime --json                  # typedHooks: before_tool_call, 0 diagnósticos   [TESTED]
```

Que el hook bloquee un `exec` real en una sesión en directo está **UNTESTED** aquí (requiere un modelo y un Gateway en
marcha). Cubre las llamadas a herramientas del propio OpenClaw; un arnés lanzado por ACP necesita su propia puerta
(hook de Claude Code, reglas de Codex). Detalle: [`examples/plugins/`](./examples/plugins/).

## 11. Automatización

```bash
openclaw automations create --name day-start --cron "30 8 * * 1-5" --tz Europe/Madrid \
  --session isolated --announce --disabled \
  --message 'Run $day start in /ruta/al/repo and brief me.'
openclaw automations run <id>       # una ejecución supervisada
openclaw automations enable <id>
openclaw automations runs
```

Opciones confirmadas con `--help` [TESTED]; crear una tarea requiere un Gateway en marcha y autenticado (el intento sin
conexión falló con "requires credentials" [TESTED]). Regla para las ejecuciones desatendidas: una automatización
**anuncia**; nunca publica, hace push, abre una PR ni escribe a un interesado. `$day end` se detiene en la vista previa
del push.

### CI

`openclaw agent exec` es el punto de entrada efímero para scripts y pipelines; sigue inyectando el `AGENTS.md`
existente, órdenes permanentes incluidas [docs]. Sin credenciales que puedan hacer push; un paso que controla una
persona decide qué se publica. Detalle: [`examples/automation/`](./examples/automation/).

---

# PARTE 2 — La metodología

## 12. Metodología

Todo el material de fondo (flujo de 11 etapas, ejemplo real de principio a fin, precedencia de herramientas) está en
[`examples/methodology/`](./examples/methodology/). Resumen:

### El flujo real (ver [`methodology/WORKFLOW.md`](./examples/methodology/WORKFLOW.md))
Agente = colaborador disciplinado; la autonomía se gana decisión a decisión. 11 etapas encadenadas por **puertas
deterministas**: orientarse (`$kg` + historial + estado) → triaje de entrada contra el **contrato de salida** →
regresión frente a preexistente → investigar con un **oráculo determinista** (antes de la llamada de pago al LLM) →
**fichero de plan** + acuerdo (la orden permanente "ticket work" se detiene aquí; la puerta es el "sí" del humano al fichero) → TDD RED→GREEN → verificar
(unitarios + acotados + regresión + contrato vía el *wrapper* Y dentro de la imagen desplegada) → documentar →
**sanear** (`$sanitise-diff` sobre las líneas añadidas) → traspaso (el agente **no** hace push/PR/deploy salvo
que se le pida explícitamente — órdenes permanentes + el plugin `git-gate`; lo hace el humano) → revisión +
persistir (`$kg-refresh` si aplica — ver §16).
Diagrama: [`methodology/flow.png`](./examples/methodology/flow.png) (fuente `flow.mmd`, render
`render_flow.py`). Caso concreto de principio a fin:
[`methodology/REAL_EXAMPLE.md`](./examples/methodology/REAL_EXAMPLE.md).

> **La puerta de salida son CINCO comprobaciones** (no solo "pasan los tests"):
> **(0) valida el instrumento de medida antes de fiarte de él** — cualquier `_diag_*`/`_sweep_*` que informe una
> decisión de envío se ejecuta primero contra un **caso de respuesta conocida**, y ese resultado se registra junto al
> hallazgo; nunca envuelvas la medición en tu propio `try/except → return False`;
> (1) reproduce en la **etapa de salida real** — el *wrapper* que reconstruye el contrato, no una función interna
> `extract()`; (2) el JSON local cumple el contrato, y **se verifica sobre la LISTA de miembros, nunca sobre un
> total**; (3) verifícalo **dentro de la imagen desplegada** (descarga/construye la imagen de runtime, monta el `src`,
> vuelve a ejecutar); (4) **mira la salida** renderizada, a ojo, antes del PR — para cambios de geometría/resaltado,
> los artefactos antes/después son **obligatorios**.
> Los tests en verde no son prueba de lo que se despliega. Idéntica en función a la puerta de Claude Code y Cursor —
> solo cambia qué agente la ejecuta.
>
> **Cinco formas en que una puerta en verde no prueba nada** — las cinco nos han mordido:
> **Instrumento roto.** Saltarse el constructor para sondear un predicado barato deja sin asignar todos los atributos
> que no se te ocurrió asignar; si el método lee uno y tiene su propio `try/except`, el error se traga y vuelve como un
> `False` plausible. La sonda informa entonces un "no" seguro y uniforme para **todos** los casos. Canario contra una
> respuesta conocida, siempre.
> **Un total que cuadra.** Un recuento que cae en lo esperado **no** es un test superado: un elemento añadido por error
> y otro quitado por error se cancelan exactamente. Afirma sobre **títulos/ids**, no sobre `len(...)`; y cuando la
> corrección tiene una dirección conocida, mide un **delta** contra una línea base (ganados/perdidos), no dos totales.
> Cuanto más se acerque un número al esperado, **más** sospechoso debería resultar, no menos.
> **Una puerta que no podía fallar.** Si el corpus de referencia no contiene ningún ejemplo positivo de la forma que
> acabas de tocar, la ejecución limpia prueba **la no-regresión y nada más**. Dilo explícitamente, y nombra qué aporta
> en su lugar la evidencia de corrección. (Caso real: un detector que salta en **0 de 190** documentos del corpus —
> `fires=0` se lee igual tanto si el código es correcto como si está completamente roto.)
> **Un canario que nunca aplicó la perturbación real.** El instrumento puede ser impecable y aun así no probar nada,
> porque lo que hace a los datos **no es lo que hace producción**. Caso real: el test sintético renombró los
> *contenedores* y alteró el 4% de los elementos, recuperó el **100%** del mapeo y se dio por "verificado"; la
> reconstrucción real cambió algo que el test nunca tocó — los **identificadores de los propios elementos**, el 88% de
> ellos — y la recuperación cayó por debajo del **1%**. Antes de fiarte de un canario en verde, di en una frase *qué
> le hace producción a estos datos* y comprueba que el canario hace lo mismo. Si no puedes, la puerta está **sin
> probar**: "el test que pude construir pasó" no es "el riesgo está retirado".
> **Una puerta estructural leída como semántica.** Comprobar que todo está presente, es único y está bien conectado no
> dice **nada** sobre si algo de ello es *correcto*. Caso real: una migración informó un estado de salud impecable —
> todos los grupos emparejados, ninguno perdido, cero huérfanos — mientras el **56%** de los nombres trasladados no
> describían aquello a lo que estaban asociados, porque el emparejamiento había recurrido a un proxy superficial. Un
> nombre erróneo es **peor** que uno ausente: el ausente plantea una pregunta, el erróneo la responde mal y manda a la
> siguiente persona al sitio equivocado. Cuando la corrección de un valor es una cuestión de **significado**, ninguna
> comprobación automática la retira — programa la lectura humana y dilo en la descripción de la puerta.
>
> **El contrato de salida es un documento vivo.** Cuando un cambio altera lo que se emite, consulta la regla que lo
> gobierna **antes** de diseñar la corrección y haz exactamente una de tres cosas: **cumplirla**, **revisarla** como
> parte del mismo cambio, o **registrar** por qué queda fuera de alcance. Las tres son válidas; **el silencio no**.
> Cita la regla por **identificador estable** (nunca por ruta de fichero), y no la conviertas en una puerta de CI: la
> decisión tiene **tres valores**, y una comprobación binaria bloquearía precisamente el resultado correcto de
> "revisar la regla".
>
> **¿De dónde sale el número "esperado"?** "El otro entorno devuelve X" es evidencia **sobre ese entorno**, nunca una
> especificación — y si ese entorno ejecuta la misma ruta de código que estás corrigiendo, igualarlo reproduce el bug.
> Deriva el objetivo de la estructura del documento y del contrato, y dilo claramente cuando la expectativa del ticket
> sea errónea (caso real: el ticket decía 12; la respuesta correcta era 13).

> **El autor no mueve su propia portería** (revisión 2026-12-06.3). Una sesión que escribe el código *y* su
> test también puede hacer pasar el test cambiando el test — quitar un assert, aflojar un valor esperado,
> marcarlo skip. Así que, una vez confirmado el RED, sus aserciones quedan **congeladas**: registra el commit
> RED, ejecuta [`scripts/test_integrity_gate.py`](./docs/ai-agents-code-methodology/scripts/test_integrity_gate.py)
> `--base <red-sha>` con la herramienta `exec` de OpenClaw antes de declarar GREEN, y que **solo la persona** apruebe
> un debilitamiento, con su motivo, en `.test-integrity-allow`. La puerta falla cerrada y se validó a sí misma
> con un fichero de tests vaciado. Para helpers puros sobre *formas* de entrada, añade un test de propiedades
> cuyos generadores incluyan a propósito los bordes (vacío, un carácter, el token al principio/final, longitud
> máxima) — un generador de rango completo rara vez encuentra el borde — y luego planta el bug y míralo ponerse
> en rojo antes de fiarte del verde.
>
> **Haz el canario de lo negativo, no solo de lo positivo.** Un resultado limpio ("nada encontrado", "sin
> regresiones") es la lectura que hay que demostrar capaz de cambiar. Los fallos más caros aquí son
> **instrumentos que informan de éxito sin hacer nada** — una salvaguarda cuya comprobación nunca se ejecuta,
> un contador cuyo patrón nunca coincide, un bloqueo cuyo error de lectura se convierte en "desbloqueado". La
> revisión de código no los ve y los tests afirman lo mismo equivocado; solo un caso de respuesta conocida que
> *debería* fallar puede. Si no puedes construir ese caso, no tienes una puerta — tienes un comentario.
>
> **Persistir = elementos de conocimiento.** La etapa 11 escribe cada lección / restricción / decisión /
> convención duradera una sola vez, como `data/changes/knowledge/<owner>/<fecha>-<slug>.md` con su **dominio**
> (`[product]`, `[methodology]` o ambos); la memoria del agente — en OpenClaw, `MEMORY.md` y las notas diarias — guarda solo el
> estado en curso. `$day end` lo pide cada día.

### Precedencia de herramientas (ver [`methodology/tools.md`](./examples/methodology/tools.md))
`AGENTS.md` no solo dice *qué* hacer, sino **con qué herramienta y en qué orden**
(barato→caro, determinista→probabilista):
```
Orientarse     -> $kg (grafo de conocimiento de tickets) · STATUS.md/registros · git · gh   (sin inferencia)
Navegar        -> CodeGraph codegraph_explore (MCP): fuente+rutas+radio de impacto (trátalo como YA leído)
Comprob. refac -> Serena find_referencing_symbols (MCP)  OBLIGATORIO antes de renombrar/borrar
Diagnosticar   -> oráculo determinista (parser/validador/_diag_*.py)  (sin inferencia, reproducible)
Entorno        -> CLI cloud (logs, config de funciones, colas/DLQ)   (perfil de solo lectura)
Contrato       -> Playwright (MCP, activado para la compuerta) / navegador contra el endpoint de salida
Desplegado     -> Docker: reproducir dentro de la imagen de runtime (etapa real = wrapper); tests verdes != lo que se envía
Solo al final  -> el turno del agente, para VERIFICAR la corrección (no para diagnosticar)
```

### Permisos del método (mecanismo distinto, misma política)
Claude Code: allowlist curada a mano en `settings.local.json`. Cursor: reglas + aprobaciones + hooks +
`permissions.json`. Pi: sin diálogos, una extensión. Codex: sandbox, reglas, hook. **OpenClaw: cuatro capas** —
(1) **`tools.exec.mode ask`** en lugar del `full` por defecto; (2) el **plugin `git-gate`** bloquea push y
modificaciones de PR en `exec`, algo que una allowlist de ejecutables no puede expresar; (3) el **sandbox** para las
sesiones que no son la principal; (4) los **permisos ACPX** (`approve-reads`, `fail`) para los arneses de
programación, cuyas propias puertas funcionan dentro. Las órdenes permanentes llevan el orden de herramientas y la
regla de "nada de push sin preguntar". No intentes portar el JSON de `allow` — reimplementa la
*política*.

---

## 13. Las herramientas del método

**Setup / smoke test de las herramientas en un repo de demo:**
[`AGENT_SETUP_TOOLS.md`](./docs/ai-agents-code-methodology/AGENT_SETUP_TOOLS.md).

### CodeGraph ([`examples/codegraph/`](./examples/codegraph/)) — inteligencia de código local (vía MCP)
Índice tree-sitter → SQLite en `.codegraph/` (sin API keys). Devuelve símbolos + rutas de llamada + radio de impacto +
**indicadores de cobertura de tests**.
```bash
codegraph init        # crea .codegraph/ y construye el índice   codegraph sync   # incremental tras editar
codegraph explore "<symbol|question>"       # fuente + rutas + radio de impacto, en 1 ida y vuelta
codegraph impact|callers|node <symbol>      # radio de impacto / llamadores / 1 símbolo + rastro
openclaw mcp set codegraph "{\"command\":\"codegraph\",\"args\":[\"serve\",\"--mcp\",\"--path\",\"$PWD\"]}"
```
Queda en `mcp.servers` dentro de `openclaw.json`. Es la **primera** herramienta de navegación (antes de grep/read);
trata el código que imprime como **ya leído**. Fija `--path` (absoluta, una vez por máquina; una entrada por repo en un
Gateway que sirve a varios). En WSL2 `/mnt` el watcher puede perder cambios → `codegraph sync` después de editar.
Detalle: [`examples/codegraph/`](./examples/codegraph/).

### Serena ([`examples/serena/`](./examples/serena/)) — navegación semántica vía LSP (MCP)
```bash
openclaw mcp set serena '{"command":"uvx","args":["--from","git+https://github.com/oraios/serena","serena","start-mcp-server","--context","agent","--project","/ruta/absoluta/al/repo"]}'
```
No se ha ejecutado con OpenClaw en este volumen. `--context agent` es el preset genérico de Serena. Herramientas clave:
`find_symbol`, `get_symbols_overview`, `search_for_pattern` y, sobre todo, **`find_referencing_symbols`** — la
comprobación **precisa** antes de renombrar o borrar: distingue métodos homónimos por clase, donde el `impact` plano
de CodeGraph los mezcla. Complementa a CodeGraph, no lo sustituye.

### GSD ([`examples/gsd/`](./examples/gsd/)) — el método convertido en herramienta
Ciclo por fases con estado versionado en `.planning/` y agentes especializados (`gsd-planner`, `gsd-plan-checker`,
`gsd-executor`, `gsd-code-reviewer`, `gsd-verifier`, …). La descripción en npm del paquete oficial incluye "Claude
Code, OpenCode, Gemini and Codex" entre sus destinos; no incluye OpenClaw. OpenClaw puede ejecutarlo dentro de
Claude Code lanzado por ACP. **No se ha instalado ni probado en este volumen.**

**Equivalente práctico en OpenClaw (sin paquete):**
```
fichero de plan en data/changes/<id>/  -> puerta de discusión -> plan (la persona aprueba antes de tocar código)
orden permanente "ticket work"         -> se detiene en el plan; la implementación, en un worktree gestionado
$methodology-plan                      -> rellena la plantilla de plan
subagente de solo lectura              -> revisión del plan y del diff (examples/delegation/)
data/changes/                          -> el mismo estado que en Claude Code (no el .planning/ de GSD)
```
> **Honestidad — ¿lo usamos aquí?** **No.** El proyecto real usa el flujo de 11 etapas + `data/changes/`, ajustado a
> correcciones por ticket sobre un servicio en producción. GSD tiene más sentido en un **greenfield con varios
> componentes**. Si se ejecuta en un arnés lanzado por OpenClaw, las compuertas de la metodología van por encima: GSD organiza el trabajo,
> no es dueño del merge.

---

## 14. Transferir la metodología

Material real: [`docs/ai-agents-code-methodology/`](./docs/ai-agents-code-methodology/) —

- **OpenClaw:** [`OPENCLAW_ADAPTATION.md`](./docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md) + superficie
  [`openclaw/`](./docs/ai-agents-code-methodology/openclaw/) (`workspace/AGENTS.md.example` con las órdenes
  permanentes, `project-AGENTS.md.example`, `openclaw.json5.example`, `plugins/git-gate/` + pruebas, skills `day`,
  `atlassian`, `evidence`, `preview`, `kg`, `kg-refresh`, `methodology-plan`, `sanitise-diff`, `knowledge-capture`).
- Compartido: [`TRANSFER_AND_BOOTSTRAP.md`](./docs/ai-agents-code-methodology/TRANSFER_AND_BOOTSTRAP.md),
  [`templates/`](./docs/ai-agents-code-methodology/templates/).
- El mismo paquete sigue incluyendo las adaptaciones a Codex, Cursor, Pi y Copilot
  ([`CODEX_ADAPTATION.md`](./docs/ai-agents-code-methodology/CODEX_ADAPTATION.md),
  [`CURSOR_ADAPTATION.md`](./docs/ai-agents-code-methodology/CURSOR_ADAPTATION.md),
  [`PI_ADAPTATION.md`](./docs/ai-agents-code-methodology/PI_ADAPTATION.md),
  [`COPILOT_ADAPTATION.md`](./docs/ai-agents-code-methodology/COPILOT_ADAPTATION.md)).

**Lo que viaja sin cambios:** plan→acuerdo→implementar · verificar contra el contrato del consumidor · resolver la
clase general · rastro duradero · el humano es dueño de todo lo externo.

**Lo que cambia — la superficie (de Claude Code a OpenClaw):**
```
Una sesión que abre una persona      -> un Gateway siempre encendido: canales, planificador, subagentes
CLAUDE.md / ~/.claude/CLAUDE.md      -> AGENTS.md del workspace (órdenes permanentes) + AGENTS.md del repo en worktrees
Skills ~/.claude/skills/  (/kg)      -> skills.load.extraDirs o <workspace>/skills ($kg) — MISMO SKILL.md + requires
.claude/commands/*.md                -> skills invocadas como $nombre o /nombre
Allowlist settings.local.json        -> tools.exec.mode (¡por defecto full!) + allowlist de ejecutables
Hooks (exit 0/2, stdin JSON)         -> plugin before_tool_call -> { block: true } (git-gate)
Modo plan                            -> orden permanente + fichero de plan + worktree gestionado
Subagentes (Task) + Agent Teams      -> sessions_spawn; programación con Claude Code / Codex por ACP
claude -p (headless)                 -> openclaw agent exec (sigue inyectando AGENTS.md)
/loop, cron externo                  -> openclaw automations (--cron, --tz, --announce)
Auto-memoria (MEMORY.md)             -> MEMORY.md + memory/AAAA-MM-DD.md + registros
MCP .mcp.json                        -> mcp.servers en openclaw.json, openclaw mcp set
GSD                                  -> no nativo; ficheros + orden permanente + skills, o GSD dentro de un arnés
```

**Bootstrap (bash):** ver el bloque en
[`openclaw/README.md`](./docs/ai-agents-code-methodology/openclaw/README.md) — órdenes permanentes en el `AGENTS.md` del
workspace, orientación del proyecto en el `AGENTS.md` del repo, `tools.exec.mode ask`, las carpetas de skills en
`extraDirs`, el plugin `git-gate` enlazado, ACPX en `approve-reads` + `fail`. Después, `openclaw exec-policy show`,
`openclaw skills check` y `openclaw plugins inspect git-gate --runtime --json`.

**Alternativa sin grafo de conocimiento de tickets** (el 80% del valor, setup mínimo): `STATUS.md` con lo más reciente
primero + carpetas por ticket · búsqueda léxica por síntoma/símbolo/campo del contrato · historial de commits
(solapamiento de ficheros) · una sección corta de "zonas peligrosas".

**Checklist del primer día:** rellena `STATUS.md` · 3-5 invariantes en `SHARP_EDGES.md` · define el contrato de
salida en `AGENTS.md` · comandos de test acotados · demuestra una vez que la puerta de git salta (`node --test` + una petición real de "git push") · un issue completo
con RED→GREEN + verificación de contrato.

---

## 15. Sincronización de máquinas

Dos mecanismos, y **no** compiten: **(A)** tarball+USB para la *puesta en marcha completa de una máquina*, y
**(B)** almacenamiento de objetos compartido (S3) para el *registro de ingeniería del día a día*.

### A. Puesta en marcha completa: tarball + USB (asimétrica)

Procedimiento real (saneado) — ver [`methodology/machine-sync.md`](./examples/methodology/machine-sync.md);
runbooks de la instalación real en [`docs/synchro/`](./docs/synchro/). El runbook original nació en Claude Code —
la tabla de adaptación:
```
Claude Code                          OpenClaw
Puntero en CLAUDE.md                 Punteros en el AGENTS.md del workspace y en el del repo
Empaquetar ~/.claude (skills+memoria) El workspace viaja como su propio repo git privado; skills del kit + git-gate desde el paquete
                                     NUNCA ~/.openclaw/ entero (credenciales, tokens de canal, sesiones)
MCP codegraph en ~/.claude.json      Volver a fijar las rutas de openclaw.json (workspace, extraDirs, plugin, --path) en el portátil
Skill de Claude /kg-refresh          $kg-refresh + mismos scripts kg_refresh.sh (paso de extracción: ver §16)
```
**Asimétrica:**

```bash
# SALIDA (principal -> portátil): COPIA COMPLETA. -h desreferencia enlaces simbólicos (crítico para un .aws enlazado);
# se excluyen venvs/node_modules/cachés.
WS=$(ls -d /mnt/*/WORKSPACE 2>/dev/null | head -1)        # DERIVA la raíz, no la supongas
tar -czhf ~/ws-migration-$(date +%Y%m%d).tar.gz \
  --exclude='*/node_modules' --exclude='*/.codegraph' --exclude='*/.venv' --exclude='*/__pycache__' --exclude='*.pyc' \
  -C "$(dirname "$WS")" "$(basename "$WS")" \
  -C /home/$USER .aws .ssh                  # el workspace de OpenClaw viaja por su propio repo git
# USB: WSL no monta automáticamente un USB conectado tras el arranque -> sudo mount -t drvfs F: /mnt/f ; copia, sync,
# y verifica byte a byte (stat -c %s de origen y destino coinciden) antes de expulsar.
# En el destino: target-setup.sh -> reinstala la CLI de CodeGraph, corrige el --path del MCP a la raíz real
# del portátil, reconstruye el índice; luego openclaw onboard (las credenciales no viajaron) y volver a fijar openclaw.json.

# ENTRADA (portátil -> principal): SOLO EL DELTA. El código ya está en el host de git.
git fetch origin                                      # la única operación de red (solo lectura)
cp data/changes/STATUS.md data/changes/STATUS.md.mainbak   # copia de seguridad PRIMERO
tar -xzf "$TARBALL" -C "$REPO"                         # solo los docs en gitignore bajo data/
diff data/changes/STATUS.md.mainbak data/changes/STATUS.md # ¿solo añadidos? se queda. ¿ediciones propias? PARA
```

**Dos huecos, dos subcomandos idempotentes** (el workspace lleva un grafo `kg` — §16): en un portátil nuevo,
`kg_refresh.sh bootstrap` instala las herramientas que no viajan y fija el intérprete; y como la memoria de OpenClaw es
por agente y por máquina, decide explícitamente qué viaja: `snapshot-memory` aparca las notas de memoria bajo
`data/` (para que viajen) y `restore-memory` las vuelve a fusionar con copia de seguridad en la máquina principal,
antes de `kg-refresh`. Punto de entrada único para el agente del portátil: `LAPTOP_START_HERE.md`. El grafo es un
artefacto **derivado**: se reconstruye allí donde esté el corpus. **Pero la capa de nombres curados sí viaja en
ambos sentidos** — vive dentro del árbol generado y nada la regenera (ver §15B y la Parte 3).

Salvaguardas (el aterrizaje lo conduce **un agente**, con un `INSTRUCTIONS.md` escrito *para* él): solo acciones no
destructivas (renombrar, no borrar; nunca dos operaciones de mover a la vez en un montaje de Windows); sin escrituras
de git al remoto (la puerta global de git impone push/PR); PARA y pregunta en caso de duda; el binario de la CLI cloud
**no** viaja en el paquete (reinstalar + volver a iniciar sesión) — lo mismo para la CLI de CodeGraph y el índice
`.codegraph/`. El humano es dueño de las acciones externas; el agente prepara e informa con evidencias.

### B. El registro compartido: `data/` sobre S3

El tarball resuelve el **transporte**, no la **compartición**. Añade una tercera máquina y una segunda persona y
aparecen tres costes: el registro está en gitignore → **no se puede enlazar** desde un ticket o PR; mover degenera en
archivarlo todo; y cada compañero acaba con **su propio índice privado** de la misma historia. Runbook completo:
[`docs/synchro/s3-sync/README.md`](./docs/synchro/s3-sync/README.md); scripts:
[`examples/methodology/s3-sync/`](./examples/methodology/s3-sync/).

```bash
# Dry-run es el valor POR DEFECTO: nada se transfiere hasta --go
./data-pull.sh            # vista previa  ->  ./data-pull.sh --go
./data-push.sh            # vista previa  ->  ./data-push.sh --go
./mount-data.sh           # vista compartida en vivo, SOLO LECTURA (~/s3-<name>-data)
./validate.sh             # una máquina no está configurada hasta que esto imprima MACHINE READY
```

| Regla | Por qué |
|---|---|
| El alcance crece **en fases revisadas** | Empezó estrecho (`changes/**/*.md` + el grafo) y se amplió en fases revisadas, con el responsable aprobando cada paso. **Cada ampliación es un evento de seguridad**: escanea primero, **pon un canario al escáner** (un escaneo "limpio" no cuenta nada hasta que haya cazado un secreto plantado), y luego **concilia** — un informe de transferencia limpio solo dice *"lo que me pidieron enviar, lo envié"*. |
| **Escribir vía sync, leer vía montaje de solo lectura** | El almacenamiento de objetos no tiene bloqueos ni renombrado atómico: un montaje con escritura corrompe, y te enteras semanas después. |
| Dry-run por defecto; `--delete` es una opción aparte | Un espejo exacto desde una vista local desactualizada **borra** lo que un compañero acaba de subir. |
| **El borrado deliberado es una herramienta, con lápida** | `aws s3 sync` no distingue "borrado a propósito" de "ausente": un fichero borrado a mano **volvió dos veces**. `delete.sh` (solo el publicador) borra **un** fichero y añade una lápida a `_deletions.jsonl`; cada pull lo aparta (nunca `rm`) y cada push lo excluye. Un push que **no puede leer** la lista se niega (`exit 5`). |
| Docs = fuente de verdad; el grafo es **derivado** | Los ficheros por ticket casi nunca colisionan. El grafo generado es el **único** punto real de contención → **una** máquina lo publica. |
| **"Derivado" es una propiedad del fichero, no de la carpeta** | Dentro del árbol generado vive un fichero **escrito a mano** (los nombres curados de las comunidades) que nada regenera: en una reconstrucción sobrevivió **<1%**. Clasifica por fichero — *fuente* / *derivado* / *escrito dentro de derivado* — y trata el tercero como fuente. |
| **Los pares deben moverse juntos** | Sync compara **objeto a objeto** → grafo nuevo + nombres viejos = nombres pegados a la comunidad equivocada, **sin error**. Sella la capa con una **huella del grafo** y haz que el chequeo de salud falle ruidosamente. |
| **Coordinar sin bloqueos** | Cada contribuidor escribe **su propio fichero** en una cola (`kg_refresh.sh request` → `refresh_queue/<utc>-<machine>.request`). Claves distintas nunca colisionan. |
| **La recuperación CADUCA — y cada usuario es dueño de su trabajo** | El versionado suele venir con una regla de ciclo de vida que **caduca las versiones no actuales a los 30 días**. Dilo en el onboarding: *haz pull antes de editar, push de lo que cambiaste, y si desaparece algo tuyo, dilo dentro del mes.* |
| **Los registros compartidos son de solo-añadir** | `STATUS.md`, `FOLLOWUPS.md`… El último en escribir gana, sin fusión: **reescribir uno borra en silencio la línea de otro**. Un aviso en el pull prácticamente no tiene falsos positivos. |
| **El almacén compartido gana en caso de divergencia** | *"Lo tengo en local"* deja de ser un argumento cuando la versión de otro es la publicada. |
| **Protege AMBAS direcciones** | Medido: dos máquinas editaron el registro de estado la misma tarde; el segundo push sustituyó al primero — **11 líneas perdidas, sin conflicto, sin error**. Protege el push: si la copia almacenada cambió desde tu último sync, **niégate (exit 4 / `REFUSED`)**. Vía de escape `--allow-clobber`, documentada con la razón para no usarla. |
| **Un fichero por máquina necesita exactamente UN escritor, impuesto en la herramienta** | Nuestra herramienta subía la copia que cada máquina tenía del fichero de todos, haciendo retroceder el registro de un compañero. **El primer síntoma fue una conclusión errónea sobre una persona.** |
| **Una salvaguarda que da falsas alarmas el primer día enseña a la gente a saltársela** | La salvaguarda ahora pregunta: *¿esta subida cambiaría realmente el objeto almacenado?* **La tasa de falsos positivos de una salvaguarda es una propiedad de seguridad.** |
| **Guarda v2: todos los ficheros, en ambas direcciones** (2026-11-27) | La guarda de ficheros hub cubría un puñado; una máquina que no había hecho pull subió copias viejas de los documentos de ticket de un compañero encima de sus ediciones **tres veces en una semana**. Ahora, por clave: cambiado solo en el almacén → se toma el suyo (push: `stale … skipped`); solo aquí → se conserva el nuestro (pull: `keep …`); en ambos → **pull exit 6 / push exit 4**, se fusiona y luego `--mark-merged`. Una edición del mismo tamaño es invisible para `aws s3 sync`, así que la guarda la descarga ella misma. |
| **Haz reversible una sobrescritura antes de hacerla** | Toda operación masiva que pueda sustituir trabajo local guarda una instantánea de lo que va a sustituir, imprime la lista y dice el comando para deshacerlo. La pérdida de una sincronización rutinaria que "salió bien" es silenciosa y se descubre días después, si se descubre. |
| **Un nombre no es una identidad entre sistemas** | Antes de sincronizar dos sistemas, pregunta si ambos tratan los nombres igual — mayúsculas, normalización Unicode, separadores de ruta, límites de longitud. Un nombre de fichero de macOS llevaba U+202F antes de "PM"; una clave tecleada nunca coincidía. Construye los borrados a partir de un listado (`delete.sh --find`), nunca de una ruta tecleada. |

**La parte específica del agente — la máquina tiene un rol.** Cada máquina declara `MACHINE_NAME` /
`MACHINE_ROLE` en su `config.env`; `identity.sh --write` genera un `IDENTITY.md` **local a la máquina**, y `AGENTS.md`
**apunta a él**, así que cada sesión de OpenClaw lee primero su propio rol. `IDENTITY.md` es el único fichero que **no** debe
ser igual en todas partes: en gitignore, nunca sincronizado, nunca empaquetado. (En OpenClaw el puntero puede vivir en el
`AGENTS.md` del repo o en el `AGENTS.md` del workspace — el workspace ya es por agente.)

**Y el hábito necesita un mecanismo, no un párrafo.** "Pull al empezar, push al terminar" estuvo en el documento de
operaciones **durante meses y no se hacía** en la misma máquina que publicaba. La solución empaqueta los dos momentos
en una rutina invocable y **consciente del rol** — `day start` / `day end` — invocada en OpenClaw como
**`$day start`** (o con la automatización `day-start`). Ejemplo práctico:
[`docs/ai-agents-code-methodology/openclaw/skills/day/SKILL.md`](./docs/ai-agents-code-methodology/openclaw/skills/day/SKILL.md);
scripts (genéricos pero reales): [`examples/methodology/s3-sync/`](./examples/methodology/s3-sync/). Empieza por
`config.env.example`: ese único fichero es donde vive el diseño. Cada paso peligroso está detrás de una pregunta que
responde primero, y cuando la respuesta es ambigua **para y pregunta**.

> **Antes del primer push compartido:** limpia las credenciales incrustadas en los registros — las notas de
> investigación capturan URLs firmadas y tokens **a propósito**, como evidencia. Ejecuta `$sanitise-diff` sobre
> **todo** el registro. Lo mismo para el estado propio de OpenClaw: nunca sincronices `~/.openclaw/` (credenciales, tokens de canal), y
> trata una sesión exportada como una acción hacia fuera.

> **Una salvaguarda puede desactivar en silencio el instrumento que prueba el hábito.** Un snapshot previo al
> pull instaló su propio `trap ... EXIT`; Bash guarda **un** solo trap EXIT, así que sustituyó al que escribía el log
> de actividad de sync. Los dry runs seguían registrando y **ningún pull real quedó registrado durante dos días**.
> Pregunta qué más reclama el mismo recurso de una sola plaza; y recuerda que **la ruta real y la de ensayo son rutas
> de código distintas**.

> **Mide una optimización antes de citarla.** Se predijo "de dos minutos a segundos"; se midió
> **212 s → 123 s, alrededor del 40%**. Mide una vez, apunta el número, ponle fecha.

---

# PARTE 3 — El grafo de conocimiento de tickets (graphify)

## 16. Grafo de conocimiento de tickets

**Tecnología: `graphify` — no CodeGraph.** CodeGraph es solo la analogía: si CodeGraph indexa el *código*, este grafo
indexa la **memoria del proyecto** — informes por ticket, "sharp edges", runbooks, notas de memoria. Todo el material
real está en [`docs/knowledge-graph/`](./docs/knowledge-graph/):
[`design.md`](./docs/knowledge-graph/design.md), scripts, tests, manifiesto y la salida real (seudonimizada para este
curso: claves de ticket `TKT-1xx`, clientes `ClientX`). Resumen narrativo:
[`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md).

### Las piezas

| Pieza | Qué es |
|---|---|
| `kg` (skill) | Consulta: `explain` / `path` / `find` — determinista, **sin LLM** — **funciona en OpenClaw sin cambios** (`$kg`) |
| `kg-refresh` (skill) | Reconstruye el grafo: `prepare` → extracción semántica → `finalize` — el paso de extracción usa subagentes (ver abajo) |
| [`kg_query.sh`](./docs/knowledge-graph/kg_query.sh) | Wrapper de `graphify explain`/`path` sobre `output/graph.json` + `find` |
| [`kg_refresh.sh`](./docs/knowledge-graph/kg_refresh.sh) | Extremos deterministas: `prepare` / `finalize` / `bootstrap` / `snapshot-memory` / `restore-memory` / `request` / `queue` |
| [`build_manifest.py`](./docs/knowledge-graph/build_manifest.py) / [`stage_corpus.py`](./docs/knowledge-graph/stage_corpus.py) | Enumeran y preparan el corpus con nombres que preservan la procedencia |
| `test_kg_corpus.py` · `test_kg_query.py` · `test_kg_refresh.py` | Los extremos están **probados** — el pipeline es infraestructura |
| [`manifest.txt`](./docs/knowledge-graph/manifest.txt) | El corpus explícito y comparable con diff (~116 ficheros, ~196k palabras) |

**¿`kg` es un slash command o una skill? Una skill** — lleva **assets** (los wrappers de shell), tiene una
**`description`** para que el agente la seleccione automáticamente en la etapa de orientación, y `kg-refresh`
**orquesta un paso del propio agente**. En OpenClaw las definiciones se cargan desde la carpeta del kit con
`skills.load.extraDirs` — el **mismo `SKILL.md`** que en Claude Code, Cursor, Pi y Codex, más una línea
`metadata.openclaw.requires`; OpenClaw tolera las claves que no conoce (nuestra línea `version:`) **[TESTED: Ready and
visible to model]**, y se invoca como `$kg` en lugar de `/kg`.

### Construir y consultar

```bash
# construir / refrescar (el único paso del agente es la extracción semántica, con subagentes en paralelo)
kg_refresh.sh prepare        # manifiesto -> preparar _corpus/ -> copiar a un scratch FUERA del repo
                             # extracción de nodos/aristas + clustering -> HTML/JSON/informe   <- paso del agente
kg_refresh.sh finalize       # copiar artefactos a output/ + comprobación de fugas (nada fuera de data/)

# consultar (cero LLM: kg_query.sh lee output/graph.json directamente)
kg explain <ticket|topic>    # los vecinos de un nodo    <- el uso más común
kg path <A> <B>              # camino más corto A<->B
kg find <substr>             # descubrir el nombre exacto de un nodo
```

> **`kg-refresh` en OpenClaw.** La extracción de `/graphify` despacha **subagentes de propósito general**. OpenClaw
> trae subagentes, así que la versión OpenClaw de la skill lanza uno por bloque de extracción con `sessions_spawn`
> (con el tope de `agents.defaults.subagents.maxConcurrent`) y deja igual los extremos deterministas. Esa ruta está
> **UNTESTED** con graphify (aquí no hay sesión real); la primera ejecución
> real debe compararse con el último grafo bueno. Alternativa: ejecutar solo el paso de extracción desde Claude Code.
> La ruta del contribuidor (`kg_refresh.sh request`) no necesita subagentes y funciona tal cual.

**El gotcha que sostiene el pipeline:** `graphify` respeta `.gitignore` y todo `data/` está ignorado → ejecutar el
detector in situ encuentra 0 ficheros; el corpus se prepara en un scratch fuera del repo y los artefactos se copian de
vuelta. Por eso `kg-refresh` es una skill y no un script.

### La salida real (ver [`output/`](./docs/knowledge-graph/output/))

- [`graph.html`](./docs/knowledge-graph/output/graph.html) — visualización interactiva con vis-network. La captura de
  la presentación se regenera con [`presentation/capture_kg_graph.py`](./presentation/capture_kg_graph.py) →
  `presentation/kg_graph.png`.
- `graph.json` — node-link de NetworkX; aristas **tipadas** (`relation`) con `confidence`
  (`EXTRACTED`/`INFERRED` + puntuación). Es lo que lee `kg_query.sh`.
- [`GRAPH_REPORT.md`](./docs/knowledge-graph/output/GRAPH_REPORT.md) — **507 nodos · 672 aristas · 35
  comunidades**; **92% `EXTRACTED`** · 7% `INFERRED`; god-nodes y "conexiones sorprendentes". Las comunidades
  corresponden a zonas peligrosas reales ("Letter-End & Run-in Titles", "Title Detection Failures", "PDF Extractor
  Cascade"…).

### Enganche y ciclo de vida

Enganchado a la regla de **historial primero** de `AGENTS.md` (etapa 1, Orientarse): ejecuta `$kg <ticket|topic>`
*antes* de hacer grep en `data/changes/`; una llamada saca a la luz los tickets relacionados + la zona peligrosa que
leer. Honestidad: la ganancia real es el **recall en zonas densas**; `EXTRACTED` = fiable, `INFERRED` = una pista a
verificar. Es un artefacto **derivado**: se reconstruye allí donde esté el corpus (§15).

> **Corrección: "derivado" es una propiedad del fichero, no de la carpeta.** Dentro del árbol generado vive un
> fichero **escrito a mano** — los nombres curados de las comunidades — que nada regenera. Medido en una reconstrucción
> real, **sobrevivió menos del 1%**, e incluso tras corregir la causa solo ~38% se trasladó. Clasifica **por fichero**:
> *fuente*, *derivado*, y **"escrito a mano pero viviendo dentro del árbol derivado"** — el tercero siempre viaja.
> Sella la capa con una **huella del grafo** contra el que se construyó; un sync por fichero no puede expresar
> atomicidad, así que la comprobación tiene que vivir en los datos.

> **Coste — con honestidad.** "Sin LLM al consultar" **no** es "gratis": el razonamiento caro se paga **una vez** al
> construir el grafo; cada consulta `kg` es luego un algoritmo determinista sobre `graph.json` → **cero inferencia**,
> más el coste de leer una salida corta. Se paga una vez y se cobra en cada uso — desde cualquier agente.

---

# Apéndice

## A. Tabla de equivalencias

| Concepto | Claude Code | Codex CLI (0.175.0) | OpenClaw (2026.12.7) |
|---|---|---|---|
| Qué es | agente de programación, una sesión | agente de programación, una sesión | Gateway de agentes siempre encendido (canales, planificador) |
| Instalación | `npm i -g @anthropic-ai/claude-code` / instalador | `npm i -g @openai/codex` | `npm i -g openclaw` (Node 24) |
| Binario | `claude` | `codex` | `openclaw` |
| Primera ejecución | `/login` | `codex login` | `openclaw setup --baseline` u `openclaw onboard` |
| Sin interfaz | `claude -p` | `codex exec` (solo lectura por defecto) | `openclaw agent -m`, `openclaw agent exec` |
| Instrucciones del agente | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` | `AGENTS.md` del workspace (órdenes permanentes), `SOUL.md`, `USER.md` |
| Instrucciones del proyecto | `CLAUDE.md` (+ anidados, `@imports`) | de la raíz git al cwd, uno por dir, 32 KiB | `AGENTS.md` del repo, solo en un worktree gestionado de ese repo |
| Auto-memoria | `MEMORY.md` | memories (desactivadas por defecto) | `MEMORY.md` + `memory/AAAA-MM-DD.md` |
| Sandbox | opcional | siempre activo (SO) | desactivado por defecto; `off` / `non-main` / `all` |
| Política de comandos | allow/deny en `settings.json` | `.rules` `prefix_rule` + aprobaciones | `tools.exec.mode` (por defecto `full`), allowlist de ejecutables |
| Modo plan | integrado | `/plan` | ninguno: orden permanente + fichero de plan + worktree |
| Configuración MCP | `.mcp.json`, `claude mcp add` | `[mcp_servers.<nombre>]`, `codex mcp add` | `mcp.servers` en `openclaw.json`, `openclaw mcp set` |
| Skills | `.claude/skills`, `/nombre` | `.agents/skills`, `$nombre` | `skills/` del workspace, `extraDirs`, `$nombre` / `/nombre`, requisitos con `requires` |
| Plugins | `/plugin install` | `codex plugin` | plugins nativos en el Gateway (`plugins install`) |
| Subagentes | `.claude/agents/` | roles + `.codex/agents/*.toml` | `sessions_spawn`; Claude Code / Codex por ACP |
| Worktrees | `--worktree` | `/worktree`, `exec --worktree` | `openclaw worktrees create` (rama `openclaw/<nombre>`) |
| Hooks que bloquean | hooks de `settings.json` (exit 2) | `hooks.json` (exit 2), confianza por hash | plugin `before_tool_call` → `{ block: true }` |
| Programación horaria | `/loop`, cron externo | cron externo / CI | `openclaw automations` (`--cron`, `--tz`, `--announce`) |
| Canales | ninguno | ninguno | Slack, Telegram, WhatsApp, Matrix… |
| GSD | soportado | figura como destino; no probado | no nativo; a través de Claude Code por ACP |

## B. Lista de trampas

1. Una instalación nueva ejecuta `exec` en **modo `full`, sin preguntar** (`exec-policy show`): poner `ask` o `auto` antes de cualquier canal o automatización.
2. Las entradas de la allowlist coinciden **solo con el ejecutable**: un `git` permitido también permite `git push`. Para eso está el plugin `git-gate`.
3. Los hooks internos no pueden bloquear una llamada a herramienta; solo un `before_tool_call` de plugin puede.
4. Los cambios de configuración se aplican tras `openclaw gateway restart`.
5. Los ficheros del workspace viajan en cada turno de cada sesión: `AGENTS.md` y `MEMORY.md`, cortos.
6. Los ficheros de subcarpetas del workspace no se inyectan: las reglas van en `AGENTS.md`, no en un fichero aparte.
7. Una sesión en un worktree solo ve el `AGENTS.md` del repo; `SOUL.md`, `USER.md` y `MEMORY.md` siguen saliendo del workspace del agente.
8. La documentación no coincide sobre si se cargan las `skills/` propias de un worktree: usar `skills.load.extraDirs`.
9. Una skill con un `requires` sin cumplir es invisible para el modelo: revisar `openclaw skills check` al cambiar de máquina.
10. Una skill con el mismo nombre en el workspace tapa a la copia de `extraDirs`.
11. Las instalaciones locales de plugins necesitan `--force --accept-capabilities`; los plugins nativos se ejecutan con los permisos del Gateway, hay que leerlos antes.
12. `git-gate` cubre las llamadas del propio OpenClaw, no las herramientas que ejecuta un arnés por ACP: mantener la puerta propia del arnés.
13. `openclaw automations create` necesita un Gateway en marcha y autenticado; crear las tareas con `--disabled` y hacer una ejecución supervisada.
14. Una automatización anuncia; nunca publica. `$day end` se detiene en la vista previa del push.
15. Node 22 avisa por SQLite; usar Node 24.16+ o 26.1+.
16. OpenClaw publica versiones a menudo (fechadas, con betas el mismo día): tras cada actualización, volver a ejecutar `exec-policy show`, `skills check` y `plugins inspect`.

## C. Fuentes

Verificado el **2026-12-10, OpenClaw 2026.12.7** — volver a comprobar antes de reutilizar.

- Documentación de OpenClaw: <https://docs.openclaw.ai> (también en la carpeta `docs/` del repositorio; páginas citadas
  por ruta: `concepts/agent-workspace.md`, `concepts/system-prompt.md`, `concepts/memory.md`,
  `tools/permission-modes.md`, `tools/exec-approvals.md`, `tools/exec.md`, `tools/skills.md`, `tools/subagents.md`,
  `tools/acp-agents.md`, `cli/mcp.md`, `cli/approvals.md`, `automation/standing-orders.md`, `automation/hooks.md`,
  `plugins/hooks/tool-policy.md`)
- Código: <https://github.com/openclaw/openclaw> (commit `3c9e8534d`)
- npm: <https://www.npmjs.com/package/openclaw>
- Agent Client Protocol: <https://agentclientprotocol.com>
- Especificación de Agent Skills: <https://agentskills.io>
- Notas de investigación del curso: [`docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](./docs/research/OPENCLAW_FINDINGS_2026-12-10.md)
