# OpenClaw — Guía de presentación (curso en tres partes)

> English version: [`SPEAKER_GUIDE.md`](./SPEAKER_GUIDE.md)

> Deck: [`presentation/OpenClaw_Presentation.pptx`](./presentation/) (37 diapositivas, en inglés; se regenera con
> [`presentation/build_pptx_openclaw.py`](./presentation/build_pptx_openclaw.py)).

> Guía narrativa para el curso o taller. Está escrita para **quien presenta**: cada sección corresponde a un bloque
> de diapositivas e incluye la historia que contar, los puntos clave y una frase de cierre. Público: **técnico /
> desarrolladores**. Es el **volumen de OpenClaw** de la serie, el sexto y último, tras Claude Code, Cursor, Pi,
> GitHub Copilot y Codex CLI. Misma estructura y numeración.
>
> El deck es **una sola presentación** con **tres partes**:
> - **Parte 1 — OpenClaw:** la herramienta: un Gateway de agentes siempre encendido, y la pregunta que lo cambia todo:
>   ¿quién vigila cuando se ejecuta a las 3 de la madrugada?
> - **Parte 2 — La metodología:** cómo se trabaja de verdad con un agente en producción. Es **agnóstica**: se
>   demuestra con OpenClaw y nació en Claude Code (la sección 10 es la transferencia).
> - **Parte 3 — El grafo de conocimiento de tickets:** el mismo caso completo, construido con **graphify**, que en
>   los otros volúmenes; la skill `kg` funciona sin cambios en OpenClaw.
>
> El detalle de implementación está en la [`GUIA_TECNICA.md`](./GUIA_TECNICA.md) y en [`examples/`](./examples/).
> [`docs/`](./docs/) es material de referencia de una instalación real (saneado y seudonimizado). **Demos en directo
> por diapositiva:** [`DEMO_RUNBOOK_ES.md`](./DEMO_RUNBOOK_ES.md).
>
> **Nota de verificación:** cada afirmación sobre OpenClaw sale de
> [`docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](./docs/research/OPENCLAW_FINDINGS_2026-12-10.md), verificado el
> **2026-12-10 con OpenClaw 2026.12.7**. **[TESTED]** significa ejecutado en local con un directorio de estado
> aislado, sin llamar al modelo y sin Gateway en marcha; **UNTESTED**, que necesita un proveedor de modelos, un
> Gateway en marcha o un canal (se ensaya con el runbook); **NOT DOCUMENTED**, que ninguna fuente lo dice. OpenClaw
> publica versiones fechadas: conviene volver a comprobarlo antes de dar el curso.

---

## Índice

**Parte 1 — OpenClaw**

0. [Qué es OpenClaw (encuadre)](#0-qué-es-openclaw) — diapositivas 1–2
1. [Instalación, el Gateway y la pregunta de las 3 de la madrugada](#1-instalación-el-gateway-y-la-pregunta-de-las-3-de-la-madrugada) — diapositivas 3–6
2. [Workspace, memoria y permisos](#2-workspace-memoria-y-permisos) — diapositivas 7–10
3. [Órdenes permanentes, sesiones y la puerta del plan](#3-órdenes-permanentes-sesiones-y-la-puerta-del-plan) — diapositivas 11–13
4. [MCP](#4-mcp) — diapositiva 14
5. [Skills y plugins](#5-skills-y-plugins) — diapositiva 15
6. [Subagentes, arneses y worktrees](#6-subagentes-arneses-y-worktrees) — diapositivas 16–18
7. [Hooks de plugin y automatizaciones](#7-hooks-de-plugin-y-automatizaciones) — diapositivas 19–20

**Parte 2 — La metodología (agnóstica)**

8. [La metodología: principio, flujo y puerta de cinco comprobaciones](#8-la-metodología) — diapositivas 21–24
9. [Las herramientas del método: CodeGraph, Serena, GSD…](#9-las-herramientas-del-método) — diapositivas 25–29
10. [Transferir la metodología: de Claude Code a OpenClaw](#10-transferir-la-metodología) — diapositiva 30
11. [Sincronización de máquinas (tarball + S3)](#11-sincronización-de-máquinas) — diapositiva 31

**Parte 3 — El grafo de conocimiento de tickets (graphify)**

12. [El grafo de conocimiento de tickets](#12-el-grafo-de-conocimiento-de-tickets) — diapositivas 32–36
13. [Cierre](#13-cierre) — diapositiva 37

---

# PARTE 1 — OpenClaw

## 0. Qué es OpenClaw

*Diapositivas 1 (portada), 2 (agenda).* Referencia: [`GUIA_TECNICA.md` Parte 1](./GUIA_TECNICA.md#parte-1--openclaw).

**Historia:** los cinco volúmenes anteriores eran agentes de programación: una persona abre una sesión, trabaja y la
cierra. OpenClaw es otra cosa. Es un **Gateway de agentes personal**, de código abierto y autoalojado: un proceso que
sigue encendido, gestiona tus canales de chat (Slack, Telegram, WhatsApp, Matrix…), un planificador, memoria y
herramientas, y ejecuta agentes sobre todo ello. Para el código usa sus propias herramientas (`exec`, herramientas de
ficheros, worktrees de git gestionados) o maneja los agentes de los volúmenes anteriores, Claude Code y Codex, por ACP.

**Puntos clave:**
- No es antes que nada una CLI de programación; es un orquestador al que puede despertar una tarea programada o un
  mensaje de chat.
- Eso cambia la adaptación: la metodología se convierte en **órdenes permanentes** para ese agente, y la regla que
  más importa (lo externo es de la persona) se convierte en un **hook de plugin**.
- La agenda son las mismas tres partes de cada volumen: la herramienta, el método, el grafo.

Frase de cierre: *"Los demás volúmenes preguntaban cómo trabajar con un agente mientras lo miras. Este pregunta cómo
trabajar con uno cuando no lo miras."*

---

## 1. Instalación, el Gateway y la pregunta de las 3 de la madrugada

*Diapositivas 3 (separador de la Parte 1), 4 (instalación), 5 (el Gateway), 6 (¿quién vigila a las 3 de la
madrugada?).* Referencia: [`GUIA_TECNICA.md` §1](./GUIA_TECNICA.md#1-instalación-y-cli) y §6. Material:
[`examples/setup/`](./examples/setup/).

### Diapositiva 4 — Se instala con una línea y después se configura

```bash
npm i -g openclaw                   # Node 24.16+ (Node 22 funciona con un aviso de SQLite)
openclaw --version                  # OpenClaw 2026.12.7          [TESTED]
openclaw --profile course setup --baseline                          [TESTED]
openclaw --profile course onboard   # proveedor de modelos, canales, demonio (necesita credenciales)
```

Hay que decirlo pronto: cada demo se ejecuta en un **perfil** (`--profile course` guarda el estado en
`~/.openclaw-course`), nunca en tu agente real. La configuración es un único fichero JSON5, `openclaw.json`;
`openclaw config validate` lo comprueba y `openclaw security audit` busca configuraciones peligrosas.

### Diapositiva 5 — Un proceso siempre encendido, muchas puertas

El producto es el Gateway. Las puertas: la Control UI (`openclaw dashboard`), el terminal (`openclaw tui`), un turno
desde un script (`openclaw agent -m`), CI (`openclaw agent exec`), los canales de chat para otras personas y el
planificador (`openclaw automations`). El proveedor de modelos se elige al configurar; más adelante importan tres
palancas de coste: un modelo más barato para los subagentes, un modelo más barato por automatización y un techo de
exec más estricto para un modelo más débil.

### Diapositiva 6 — ¿Quién vigila a las 3 de la madrugada?

Es la diapositiva que enmarca todo el volumen. En Claude Code o en Codex hay una persona en el bucle por
construcción: ella abrió la sesión. En OpenClaw, el agente puede arrancar por una tarea programada o por el mensaje
de otra persona en un canal. Así que cada regla de la metodología tiene que cumplirse **sin nadie delante**: las
órdenes tienen que estar escritas, las acciones peligrosas tienen que bloquearse por código y una ejecución desatendida
solo **informa**, nunca actúa hacia fuera.

Frase de cierre: *"Un agente que nunca se desconecta necesita reglas que tampoco se desconecten."*

---

## 2. Workspace, memoria y permisos

*Diapositivas 7 (workspace), 8 (memoria), 9 (modos de exec), 10 (allowlist y sandbox).* Referencia:
[`GUIA_TECNICA.md` §2](./GUIA_TECNICA.md#2-memoria) y [§3](./GUIA_TECNICA.md#3-permisos). Material:
[`examples/workspace/`](./examples/workspace/), [`examples/memory/`](./examples/memory/),
[`examples/permissions/`](./examples/permissions/).

### Diapositiva 7 — El workspace: ficheros que se inyectan en cada sesión

`~/.openclaw/workspace` es la casa del agente y su directorio de trabajo, **no un sandbox**. Sus ficheros de arranque
viajan en cada sesión, incluidas las ejecuciones programadas: `AGENTS.md` (reglas de trabajo), `SOUL.md` (personalidad
y tono), `USER.md`, `IDENTITY.md`, `MEMORY.md`, `BOOTSTRAP.md`, `BOOT.md`. Los ficheros de subcarpetas no se inyectan.
Una sesión en un worktree gestionado de un repositorio añade **solo el `AGENTS.md` de ese repositorio**.

El patrón de dos niveles de este volumen: el **`AGENTS.md` del workspace** dice qué puede hacer el agente por su
cuenta y cuándo parar; el **`AGENTS.md` del repositorio** dice cómo trabajar en ese código. `SOUL.md` es tono, nunca
una regla.

### Diapositiva 8 — Memoria: la escribe el agente, y no es el registro

Notas diarias `memory/AAAA-MM-DD.md` más un `MEMORY.md` curado; el "dreaming" promociona recuerdos a corto plazo. Es
útil, y lo escribe el modelo, en una máquina, para un agente. Por eso es una **capa de recuerdo**: las reglas van en
`AGENTS.md`, las decisiones y las pruebas van a `data/changes/`, las lecciones van a elementos de conocimiento
(`$day end`, `knowledge-capture --tool openclaw`). `MEMORY.md` debe ser corto: se paga en cada turno.

### Diapositiva 9 — Modos de exec: por defecto, full

```bash
openclaw exec-policy show                    # instalación nueva: full · sin avisos     [TESTED]
openclaw config set tools.exec.mode ask
openclaw exec-policy show                    # allowlist · pregunta si falta · fallback deny   [TESTED]
```

Cinco modos: `deny`, `allowlist`, `ask`, `auto`, `full`. **Una instalación nueva ejecuta cualquier comando sin
preguntar.** El kit fija `ask`. Sin interfaz de aprobación, la pregunta se resuelve en denegar. Es la línea de
configuración más importante del volumen, y la que el público no espera.

### Diapositiva 10 — Lo que una allowlist puede decir y lo que no

Las entradas de la allowlist casan con el **ejecutable**, no con sus argumentos: permitir `/usr/bin/git` permite
`git status` y `git push`. "git sí, git push no" no se puede expresar ahí; hace falta un hook de plugin (diapositiva
19). El **sandbox** viene desactivado; el kit usa `non-main`, de modo que las ejecuciones programadas, los subagentes
y las sesiones de canal corren en un contenedor mientras tu sesión principal sigue en el host. Los arneses de
programación por ACP llevan `approve-reads` y `fail`: una petición de escritura sin TTY termina la ejecución en lugar
de denegarse en silencio.

Frase de cierre: *"La allowlist decide qué programas existen; solo el código puede decidir qué argumentos se
permiten."*

---

## 3. Órdenes permanentes, sesiones y la puerta del plan

*Diapositivas 11 (órdenes permanentes), 12 (sesiones y contexto), 13 (la puerta del plan).* Referencia:
[`GUIA_TECNICA.md` §4](./GUIA_TECNICA.md#4-sesiones) y [§5](./GUIA_TECNICA.md#5-ventana-de-contexto).

### Diapositiva 11 — Órdenes permanentes: la metodología como descripción del puesto

Una orden permanente (standing order) es un programa en el `AGENTS.md` del workspace con cuatro campos:
**Authority** (qué puede hacer), **Trigger** (qué lo arranca), **Approval gate** (dónde se detiene a esperar a una
persona), **Escalation** (cuándo para y pregunta). El kit ([`examples/workspace/AGENTS.md`](./examples/workspace/AGENTS.md))
tiene cuatro programas: inicio del día, trabajo en un ticket, fin del día y la regeneración del grafo de conocimiento
(solo en la máquina publicadora). Todos dicen lo mismo sobre el exterior: push, PR, merge, release, despliegue y
mensajes son de la persona.

Conviene contarlo como una descripción del puesto: lo que escribirías para un compañero nuevo que trabaja de noche.

### Diapositiva 12 — Sesiones, y lo que cuesta cada turno

Tipos de sesión: principal (tú, en el host), una por conversación de canal, aislada (una ejecución programada),
subagente, ACP. Los ficheros de arranque, las descripciones de las skills elegibles y las listas de herramientas MCP
viajan en **cada turno de cada sesión**. `AGENTS.md` y `MEMORY.md` deben estar hechos de punteros; en las
ejecuciones programadas, `--light-context` y un modelo más barato. Y la sesión no es el registro: el plan, las pruebas
y el traspaso van a `data/changes/`.

### Diapositiva 13 — Sin modo plan: la puerta es un fichero y una orden

OpenClaw no tiene modo plan, así que la puerta se construye con tres piezas: la orden permanente de trabajo en un
ticket se detiene tras el plan; `$methodology-plan` escribe `data/changes/<id>/PLAN.md` y la persona dice que sí
**con palabras** (una reacción en un canal no es revisar un plan); la implementación se hace en un worktree gestionado,
en su propia rama (`openclaw worktrees create <repo> --name tkt-123` crea la rama `openclaw/tkt-123` [TESTED]).

Frase de cierre: *"¿Sin modo plan? Entonces el plan es un fichero, la parada es una orden y la rama es un worktree."*

---

## 4. MCP

*Diapositiva 14.* Referencia: [`GUIA_TECNICA.md` §7](./GUIA_TECNICA.md#7-mcp). Material:
[`examples/mcp/`](./examples/mcp/).

**Historia:** MCP es una entrada JSON por servidor en `mcp.servers` dentro de `openclaw.json`.

```bash
openclaw mcp set context7 '{"command":"npx","args":["-y","@upstash/context7-mcp"]}'   # [TESTED]
openclaw mcp list                                                                     # [TESTED]
openclaw gateway restart
```

**Puntos clave:** rutas absolutas, que se vuelven a fijar en cada máquina;
[`examples/mcp/mcp-servers.sh`](./examples/mcp/mcp-servers.sh) registra CodeGraph, Serena, Context7 y Playwright.
También existe la dirección contraria: `openclaw mcp serve` expone las conversaciones de OpenClaw a Claude Code o a
Codex, y `openclaw attach` conecta Claude Code a una sesión del Gateway.

Frase de cierre: *"Los mismos servidores que en todos los volúmenes; solo cambia el fichero que los enumera."*

---

## 5. Skills y plugins

*Diapositiva 15.* Referencia: [`GUIA_TECNICA.md` §8](./GUIA_TECNICA.md#8-skills-y-plugins). Material:
[`skills/`](./skills/), [`examples/skills-plugins/`](./examples/skills-plugins/).

**Historia:** el mismo `SKILL.md` que en los otros cinco volúmenes, más una idea nueva: los **requisitos**. Una línea
`metadata.openclaw.requires` (`bins`, `anyBins`, `env`, `config`) dice qué necesita la skill; si falta, la skill
aparece en "Missing requirements" y el modelo nunca la ve [TESTED].

```bash
openclaw config set skills.load.extraDirs '["/ruta/abs/openclaw_code_ml_engineer/skills"]' --strict-json
openclaw skills check      # audit, audit-python, deploy-staging, kg -> Ready and visible to model   [TESTED]
```

**Puntos clave:** se invocan como `$nombre` (o `/nombre`); la precedencia va del workspace hasta `extraDirs`, y una
skill con el mismo nombre más arriba oculta la copia [TESTED]. Los plugins se ejecutan dentro del Gateway y añaden
herramientas, canales, skills y hooks; el plugin del curso es `git-gate` (diapositiva 19).

Frase de cierre: *"Una skill que no puede ejecutarse no debería ofrecerse. Los requisitos lo convierten en una línea
de YAML."*

---

## 6. Subagentes, arneses y worktrees

*Diapositivas 16 (subagentes), 17 (arneses de programación), 18 (¿qué aislamiento?).* Referencia:
[`GUIA_TECNICA.md` §9](./GUIA_TECNICA.md#9-subagentes). Material: [`examples/delegation/`](./examples/delegation/).

### Diapositiva 16 — Subagentes: `sessions_spawn`

Sesión propia, contexto propio, tokens propios; el resultado se anuncia a quien lo pidió; por defecto sin
herramientas de sesión ni de mensajes. `agents.defaults.subagents.maxConcurrent` limita el paralelismo y
`subagents.model` elige un modelo más barato. Uso en la metodología: exploración de solo lectura, revisión del plan y
del diff, y el paso de extracción de `$kg-refresh`.

### Diapositiva 17 — OpenClaw arranca Claude Code o Codex

`/acp spawn claude --bind here` o `/acp spawn codex --bind here` (necesita el plugin `@openclaw/acpx`). El arnés lee
su propio fichero de proyecto y mantiene sus propias puertas: el hook de Claude Code, las reglas y el sandbox de Codex.
Dos capas: la de OpenClaw por fuera y la del arnés por dentro. Aquí se encuentran los volúmenes anteriores con este.
UNTESTED en directo en este volumen.

### Diapositiva 18 — ¿Subagente, arnés o worktree?

Un **subagente** para explorar y revisar; un **worktree gestionado** más un **arnés** para implementar un plan
acordado, en su propia rama (`openclaw/<nombre>`), que se limpia con `worktrees remove` o `gc`. Las dos filas de aviso
de la diapositiva son las dos trampas: un subagente no es un sandbox salvo que el modo de sandbox lo diga, y un arnés
arrancado por ACP no está cubierto por el hook de plugin de OpenClaw; hay que instalar su propia puerta.

Frase de cierre: *"Delega la lectura sin miedo; la escritura, delégala a una rama."*

---

## 7. Hooks de plugin y automatizaciones

*Diapositivas 19 (git-gate), 20 (automatizaciones).* Referencia: [`GUIA_TECNICA.md` §10](./GUIA_TECNICA.md#10-hooks)
y [§11](./GUIA_TECNICA.md#11-automatización). Material: [`examples/plugins/git-gate/`](./examples/plugins/git-gate/),
[`examples/automation/`](./examples/automation/).

### Diapositiva 19 — git-gate: la garantía detrás de la orden

Los hooks internos (`HOOK.md`) reaccionan a eventos y no pueden bloquear. Los **hooks de plugin** sí:
`before_tool_call` devuelve `{ block: true, blockReason }`. `git-gate` bloquea `git push`, las mutaciones de PR y
release con `gh`, las llamadas `gh api` que modifican y `git merge origin/…` en `exec`, `bash`, `process` y Code Mode;
falla cerrado ante una llamada que no puede leer.

```bash
cd examples/plugins/git-gate && node --test      # 7 pasan, con un canario de respuesta conocida   [TESTED]
openclaw plugins inspect git-gate --runtime --json   # typedHooks: before_tool_call               [TESTED]
```

Hay que ser honesto: que el hook bloquee una llamada real en una sesión en directo está **UNTESTED** aquí; demuéstralo
una vez en tu propio Gateway con una petición "haz push de esta rama". El canario forma parte de la metodología: una
puerta que nunca has visto fallar no demuestra nada.

### Diapositiva 20 — Automatizaciones: la rutina se ejecuta sola

```bash
openclaw automations create --name day-start --cron "30 8 * * 1-5" --tz Europe/Madrid \
  --session isolated --announce --disabled --message 'Run $day start in /path/to/repo and brief me.'
```

Se crea desactivada, se ejecuta una vez con supervisión (`automations run <id>`) y después se activa. Crear una tarea
necesita un Gateway en marcha y autenticado. La regla: una automatización **informa**; nunca hace push, abre un PR ni
escribe a un cliente o interesado. `$day end` se detiene en la vista previa del push. En CI, `openclaw agent exec`
sigue inyectando `AGENTS.md`; no le des credenciales que puedan hacer push.

Frase de cierre: *"La orden permanente dice lo que no debe hacer; el hook se asegura de que no pueda; la
automatización solo informa."*

---

# PARTE 2 — La metodología (agnóstica de la herramienta)

## 8. La metodología

*Diapositivas 21 (separador de la Parte 2), 22 (principio), 23 (flujo de 11 etapas), 24 (puerta de cinco
comprobaciones).* Referencia: [`GUIA_TECNICA.md` §12](./GUIA_TECNICA.md#12-metodología). Material:
[`examples/methodology/`](./examples/methodology/) (saneado).

**Historia:** herramientas sin método = caos rápido. Es la parte más valiosa del curso: cómo se trabaja de verdad
con un agente de programación en un proyecto en producción. Es la que usamos, en revisión constante. OpenClaw hace
que el método sea necesario y no opcional: un agente que trabaja sin ti necesita las paradas por escrito, y las
órdenes permanentes, la política de exec y `git-gate` son el sitio donde viven. El método decide *qué*; la
configuración del Gateway garantiza *que se cumple*.

### Diapositiva 22 — El principio
> **El agente es un colaborador disciplinado, no un piloto automático. La autonomía se gana decisión a decisión,
> no se concede en bloque.** El agente se encarga de investigar, planificar, implementar, probar y documentar; la
> persona es dueña de las decisiones de seguir o parar, del alcance y de **toda acción externa** (push, PR,
> despliegue, mensajes).

### Diapositiva 23 — El flujo de 11 etapas

![Flujo — 11 etapas](./examples/methodology/flow.png)

1. **Orientarse** — primero la historia Y primero el estado (`$kg` + `STATUS.md` + `git`/`gh`). En OpenClaw, el
   `AGENTS.md` del repositorio apunta a los registros y `$day start` lo ejecuta.
2. **Triaje de entrada** — ¿el síntoma es real en el **contrato de salida**? Si no → se rechaza, sin código.
3. **Regresión o preexistente** — reproducir contra el estado anterior.
4. **Investigar** — primero un **oráculo determinista**; el modelo se reserva para verificar.
5. **Planificar** — el plan es un **fichero** en `data/changes/<ticket>/` que la persona acepta
   (`$methodology-plan` rellena la plantilla); la orden permanente de trabajo en un ticket se detiene aquí.
6. **Implementar** — TDD: ROJO (por el motivo correcto) → VERDE, cambio mínimo, en un worktree gestionado o en un
   arnés.
7. **Verificar** — unitarios + acotados + regresión + la **puerta de salida de cinco comprobaciones**
   (diapositiva 24).
8. **Documentar** — por qué + qué + traspaso + criterios de aceptación, cada cosa **una vez**.
9. **Sanear** — `$sanitise-diff` revisa las **líneas añadidas**.
10. **Traspaso** — el agente **no** hace push/PR/despliegue; las órdenes permanentes lo dicen y `git-gate` lo
    garantiza. Lo hace la persona.
11. **Revisión + persistencia** — los hallazgos de la revisión se triagean como los de una persona;
    `$kg-refresh` si el grafo debe ver el nuevo ticket (ver la Parte 3); las lecciones,
    a `PLAYBOOK.md`.

> **¿Dónde está el coste?** Las herramientas dan hechos sin inferencia; el agente lee, razona y decide, y eso
> cuesta. El método **concentra** el coste: barato en 1–3 y 9, caro en 5–6–7. Tabla:
> [`examples/methodology/WORKFLOW.md`](./examples/methodology/WORKFLOW.md). Caso práctico:
> [`examples/methodology/REAL_EXAMPLE.md`](./examples/methodology/REAL_EXAMPLE.md): bug de QA "un campo sale vacío
> en la UI pero está en el PDF" → el contrato lo confirma → preexistente → un `_diag_pdf.py` determinista da la
> causa sin llamar al modelo → plan acordado → ROJO → arreglo estructural → verificado con el wrapper y dentro de
> la imagen desplegada → saneado → la persona hace el push.

**Revisión 2026-12-06.3.** La etapa 6 es ahora una puerta: una vez el test está en RED, el autor no puede debilitarlo. El script compara el test con el commit RED; solo la persona aprueba un debilitamiento, con su motivo.

### Diapositiva 24 — La puerta de salida son cinco comprobaciones

**(0)** canario del instrumento de medida contra un caso con respuesta conocida; **(1)** reproducir en la etapa
de salida real (el *wrapper*, no un `extract()` interno); **(2)** comprobar la **lista de miembros**, nunca un
total; **(3)** verificar dentro de la **imagen desplegada**; **(4)** **mirar** la salida renderizada.

Cinco maneras en que una puerta en verde no demuestra nada, todas reales: un **instrumento roto** (una sonda cuyo
propio `try/except` convierte errores en un `False` plausible para todos los casos); un **total que cuadra** (+1 y
−1 se anulan); una **puerta que no podía fallar** (un detector que salta en 0 de 190 documentos del corpus se lee
igual esté bien o roto); un **canario que nunca aplicó la perturbación real** (prueba sintética con 100 % de
recuperación, reconstrucción real <1 %); una **puerta estructural leída como semántica** (todo presente y
conectado mientras el 56 % de los nombres estaban mal).

Frase de cierre: *"El modelo no se gana la confianza gratis: se la gana decisión a decisión, con pruebas; y un agente
siempre encendido tiene que ganársela cada noche."*

**Revisión 2026-12-06.3.** El fallo que parece un éxito: una salvaguarda cuya comprobación nunca se ejecuta, un contador cuyo patrón nunca coincide. La revisión y los tests no lo ven; solo lo atrapa un caso que debería fallar.

---

## 9. Las herramientas del método

*Diapositivas 25 (prevalencia), 26 (CodeGraph), 27 (Serena), 28 (GSD), 29 (oráculos, Playwright, Context7, kg).*
Referencia: [`GUIA_TECNICA.md` §13](./GUIA_TECNICA.md#13-las-herramientas-del-método). Detalle:
[`examples/methodology/tools.md`](./examples/methodology/tools.md),
[`examples/codegraph/`](./examples/codegraph/), [`examples/serena/`](./examples/serena/),
[`examples/gsd/`](./examples/gsd/).

### Diapositiva 25 — La precedencia: de barato a caro, de determinista a probabilístico

OpenClaw no tiene reglas con ámbito, así que el orden vive en el `AGENTS.md` del repositorio y en la sección "tool
order" de las órdenes permanentes: *"`codegraph_explore` primero (trata el código que devuelve como ya leído);
`find_referencing_symbols` de Serena antes de renombrar/borrar; grep/read solo para literales."* Y solo funciona si
esos servidores están **registrados** en `mcp.servers`.

| Etapa | Herramienta |
|---|---|
| Orientarse (1) | `$kg` · `STATUS.md` · `git` · `gh` |
| Navegar (4) | CodeGraph `codegraph_explore` (MCP) |
| Comprobar refactor (4–6) | Serena `find_referencing_symbols` (MCP) |
| Diagnosticar (4) | Oráculo determinista (`_diag_*.py`, parser, validador) |
| Entorno (4) | CLI de la nube con un perfil de solo lectura |
| Contrato (2, 7) | Playwright MCP |
| Desplegado (7) | Docker: reproducir dentro de la imagen de ejecución |
| Solo al final (7) | La llamada al agente: para verificar, no para diagnosticar |

### Diapositiva 26 — CodeGraph en OpenClaw: una entrada MCP

Tree-sitter → índice SQLite (`.codegraph/`), local, sin claves de API; una consulta devuelve código + rutas de
llamada + radio de impacto + marcas de cobertura de tests. Se registra con
`openclaw mcp set codegraph '{"command":"codegraph","args":["serve","--mcp","--path","/repo/abs"]}'`. Ruta `--path`
absoluta, una entrada por repositorio en un Gateway que sirve a varios, y se vuelve a fijar en cada máquina.

### Diapositiva 27 — Serena

Navegación semántica vía LSP: `find_symbol`, `get_symbols_overview`, `search_for_pattern` y, sobre todo,
`find_referencing_symbols`: distingue `Invoice.process` de `Refund.process`, cosa que el impacto plano de CodeGraph
no puede. Serena no tiene un preset para OpenClaw; el kit usa el genérico `--context agent`. La entrada del servidor
**no se ha ejecutado bajo OpenClaw en este volumen**: hay que decirlo.

### Diapositiva 28 — GSD: la referencia, no una dependencia

GSD (discutir → planificar → ejecutar → verificar, agentes `gsd-*`, `.planning/`) incluye Claude Code, OpenCode,
Gemini y Codex entre sus destinos; OpenClaw no. OpenClaw puede ejecutarlo dentro de Claude Code arrancado por ACP; no
se ha instalado ni probado aquí. El equivalente solo con OpenClaw: ficheros de fase en `data/changes/`, la orden
permanente de trabajo en un ticket que se detiene en el plan, `$methodology-plan` para la plantilla y un subagente de
solo lectura para revisar el plan y el diff. **Honestidad:** el proyecto real tampoco usa GSD: el flujo de 11 etapas
+ `data/changes/` encaja con arreglos por ticket en un servicio en producción.

### Diapositiva 29 — Oráculos, Playwright, Context7, kg

Los oráculos propios (`_diag_*.py`) son código suelto que el agente ejecuta con `exec`: la respuesta barata y
reproducible. Playwright reproduce el síntoma donde lo ve el consumidor; Context7 da documentación actual de
librerías. Guía de instalación y prueba mínima:
[`docs/ai-agents-code-methodology/AGENT_SETUP_TOOLS.md`](./docs/ai-agents-code-methodology/AGENT_SETUP_TOOLS.md).

| # | Herramienta | Prueba mínima en OpenClaw |
|---|---|---|
| 1 | CodeGraph | `openclaw mcp list` muestra `codegraph`; después pedir `codegraph_explore` sobre un símbolo conocido |
| 2 | Serena | `find_referencing_symbols` sobre un método conocido |
| 3 | Playwright | abrir `https://example.com` y leer el título |
| 4 | Context7 | documentación actual de una librería |
| 5 | kg | `$kg explain <tema>` |

Frase de cierre: *"La inversión clásica, meter al modelo a diagnosticar, es justo lo que evita este orden: el modelo verifica; los oráculos diagnostican."*

---

## 10. Transferir la metodología

*Diapositiva 30.* Referencia: [`GUIA_TECNICA.md` §14](./GUIA_TECNICA.md#14-transferir-la-metodología). Kit:
[`docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md`](./docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md) +
superficie lista para copiar [`docs/ai-agents-code-methodology/openclaw/`](./docs/ai-agents-code-methodology/openclaw/).

**Historia:** la prueba de que la Parte 2 es agnóstica: el sexto agente de la serie y el primero que no es una CLI de
programación. Llevarla a Pi mostró qué era disciplina; llevarla a Codex mostró qué funciones del producto pueden
sostenerla; llevarla a OpenClaw muestra qué necesita la disciplina cuando nadie mira.

**Lo que viaja sin cambios:** plan → acuerdo → implementación · verificar en el contrato del consumidor · resolver
la clase general · rastro duradero · lo externo es de la persona.

**Lo que cambia, la superficie:**

| Claude Code | OpenClaw |
|---|---|
| una sesión que abre una persona | un Gateway siempre encendido: canales, planificador, subagentes |
| `CLAUDE.md` (+ anidados, `@imports`) | `AGENTS.md` del workspace (órdenes permanentes) + `AGENTS.md` del repositorio en los worktrees |
| Skills `~/.claude/skills/` | `skills.load.extraDirs` o `<workspace>/skills`: el mismo `SKILL.md` + `requires`, invocado `$nombre` |
| allowlist de `settings.local.json` | `tools.exec.mode` (por defecto full) + allowlist de ejecutables |
| Hooks (exit 2) | plugin `before_tool_call` → `{ block: true }` (`git-gate`) |
| Modo plan | orden permanente + fichero de plan + worktree gestionado |
| Subagentes / Agent Teams | `sessions_spawn`; programación con Claude Code o Codex por ACP |
| `claude -p` | `openclaw agent exec` (sigue inyectando `AGENTS.md`) |
| `/loop`, cron externo | `openclaw automations` |
| auto-memoria | `MEMORY.md` + notas diarias; los registros siguen siendo el registro |
| GSD | no nativo; ficheros + orden permanente, o GSD dentro de un arnés |

**El kit:** `OPENCLAW_ADAPTATION.md` más `openclaw/`: `workspace/AGENTS.md.example` con las órdenes permanentes,
`project-AGENTS.md.example`, `openclaw.json5.example`, `plugins/git-gate/` con sus tests, y las skills `day`,
`atlassian`, `evidence`, `preview`, `kg`, `kg-refresh`, `methodology-plan`, `sanitise-diff`, `knowledge-capture`, con
líneas `requires` e invocación como `$nombre`. El paquete incluye también las adaptaciones de Cursor, Pi, Copilot y
Codex.

**`kg-refresh` en OpenClaw:** el paso de extracción lanza un subagente por fragmento con `sessions_spawn`, limitado por
`maxConcurrent`. Ese camino está UNTESTED con graphify; la alternativa es ejecutar ese único paso en Claude Code.

Frase de cierre: *"Claude Code → Cursor → Pi → Copilot → Codex → OpenClaw, y las puertas no se movieron. Las
herramientas se sustituyen; la disciplina viaja."*

---

## 11. Sincronización de máquinas

*Diapositiva 31.* Referencia: [`GUIA_TECNICA.md` §15](./GUIA_TECNICA.md#15-sincronización-de-máquinas). Material:
[`examples/methodology/machine-sync.md`](./examples/methodology/machine-sync.md),
[`docs/synchro/`](./docs/synchro/), scripts en [`examples/methodology/s3-sync/`](./examples/methodology/s3-sync/).

**Historia:** los mismos principios aplicados a **operaciones**.

**A — Puesta en marcha: tarball + USB (asimétrico).** Ida = copia completa; vuelta = solo el delta de `data/` (el
código está en GitHub). En OpenClaw, el **workspace** viaja por su propio repositorio git privado; `~/.openclaw/`
(configuración, sesiones, credenciales) es **local de la máquina**, como `.aws`. En el destino: `openclaw onboard` de
nuevo, volver a fijar las rutas MCP y `extraDirs` en `openclaw.json`, volver a enlazar `git-gate`. WSL no monta solo un
USB conectado tarde; verifica la copia byte a byte.

**B — El registro compartido en S3.** El tarball resuelve el *transporte*, no el *compartir*:
- Alcance estrecho, ampliado por fases revisadas (cada ampliación es un evento de seguridad: canario del escáner
  primero).
- **Escribir con sync, leer con un montaje de solo lectura**: el almacenamiento de objetos no tiene bloqueos.
- Simulación por defecto; `--delete` es una opción aparte; el borrado deliberado pasa por `delete.sh` con una lápida.
- **Proteger las dos direcciones:** un pull te pisa a ti, un push pisa a tu compañero (11 líneas perdidas, sin error).
- **Un único publicador** para el grafo derivado; "derivado" es por fichero, no por carpeta; las parejas se mueven
  juntas. En OpenClaw, la orden permanente de `$kg-refresh` solo se ejecuta en la máquina publicadora.
- La recuperación **caduca** (versiones no actuales a los 30 días).
- **La máquina tiene un rol:** `MACHINE_NAME` / `MACHINE_ROLE` → el `IDENTITY.md` del workspace, que OpenClaw inyecta
  en cada turno. El hábito es una rutina, no un párrafo: **`$day start`** y **`$day end`**, que una automatización
  puede arrancar pero solo una persona cierra.

Frase de cierre: *"Cuando el rastro duradero pasa de una máquina a un equipo, el agente tiene que saber en qué máquina está antes de actuar."*

**Revisión 2026-12-06.3.** La guarda v2 conserva tu edición sin subir en un pull, se salta un fichero desactualizado en un push y se detiene si hay ediciones en los dos lados. Haz que una sobrescritura sea reversible antes de hacerla y, después, que no haga falta.

---

# PARTE 3 — El grafo de conocimiento de tickets (graphify)

## 12. El grafo de conocimiento de tickets

*Diapositivas 32 (separador), 33 (12a), 34 (12b), 35 (12c), 36 (12d).* Referencia:
[`GUIA_TECNICA.md` §16](./GUIA_TECNICA.md#16-grafo-de-conocimiento-de-tickets). Material:
[`docs/knowledge-graph/`](./docs/knowledge-graph/), resumen [`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md).

**Historia:** el mismo caso completo que en los otros volúmenes. Si CodeGraph indexa el *código*, este grafo indexa
la **memoria del proyecto** (informes, aristas peligrosas, runbooks, notas de memoria) y responde a *"¿qué se rompió
antes cerca de aquí?"* en una llamada, **sin LLM**. Está construido con **graphify** (CodeGraph es solo la analogía).
La copia de este repositorio está **seudonimizada**: las claves de ticket y los nombres de clientes se sustituyeron de
forma coherente, así que la estructura se conserva.

### 12a. El problema y el diseño (diapositiva 33 — [`design.md`](./docs/knowledge-graph/design.md))
~540 ficheros de informes; un bug "nuevo" casi siempre tiene contexto previo que condiciona el arreglo. Un
[`manifest.txt`](./docs/knowledge-graph/manifest.txt) **comparable con diff** (~116 ficheros, ~196k palabras),
exclusiones estrictas (binarios, traspasos repetidos, copias de viaje obsoletas). La fase 1 fue una prueba con una
decisión de mantener, ampliar o sustituir: graphify bastaba.

### 12b. El pipeline y las skills en OpenClaw (diapositiva 34)
```
kg_refresh.sh prepare   # manifest -> stage _corpus/ -> scratch FUERA del repositorio
(extracción semántica)  # el único paso del agente: lanza SUBAGENTES en paralelo
kg_refresh.sh finalize  # artefactos a output/ + comprobación de fugas
```
- graphify respeta `.gitignore` y todo `data/` está ignorado → en su sitio encuentra 0 ficheros; de ahí el scratch.
- **En OpenClaw:** `$kg` funciona sin cambios: scripts deterministas, con el requisito `python3` [TESTED: visible
  para el modelo]. `$kg-refresh` mantiene los extremos probados y lanza subagentes con `sessions_spawn` para el paso de
  extracción; ese paso está **UNTESTED** con graphify hasta una primera ejecución real. Alternativa: el paso semántico
  en Claude Code.

### 12c. La salida real (diapositiva 35 — [`GRAPH_REPORT.md`](./docs/knowledge-graph/output/GRAPH_REPORT.md))
**507 nodos · 672 aristas · 35 comunidades**; 92 % `EXTRACTED`, 7 % `INFERRED` (confianza media 0,7). Las
comunidades corresponden a zonas de peligro reales ("Letter-End & Run-in Titles", "Title Detection Failures", "PDF
Extractor Cascade"…); los nodos centrales son una lista de incorporación gratuita; las "conexiones sorprendentes"
sacan a la luz lecciones gemelas que nadie había enlazado a mano. La captura es
[`presentation/kg_graph.png`](./presentation/kg_graph.png), tomada de nuevo del `graph.html` seudonimizado.

### 12d. Uso y enganche (diapositiva 36)
```bash
kg_query.sh explain <ticket|tema>    # vecinos  <- lo más habitual
kg_query.sh path <A> <B>             # camino más corto
kg_query.sh find <subcadena>         # nombre exacto del nodo
# en OpenClaw: $kg explain <tema>
```
Se engancha en la **etapa 1 (Orientarse)**: la regla de primero la historia en el `AGENTS.md` del repositorio y la
orden permanente de inicio del día: `$kg` antes de hacer grep en `data/changes/`. Señala *qué leer*; no sustituye a la
lectura. Las partes derivadas se reconstruyen donde esté el corpus; los ficheros escritos a mano dentro del árbol (los
nombres de comunidad curados) viajan siempre.

> "Sin LLM en la consulta" no es "gratis": la inferencia cara se paga una vez en `kg-refresh`; cada consulta es un
> algoritmo determinista cuyo único coste es que el agente lea una salida corta. Frase de cierre: *"Razonar una vez, recuperar mil veces."*

Frase de cierre: *"Un paso semántico al construir, cero LLM al consultar. El grafo es el mapa; el agente, el guía, sea cual sea el agente desde el que preguntes."*

---

## 13. Cierre

*Diapositiva 37.*

**Parte 1, la herramienta:** OpenClaw se instala con una línea y funciona como un Gateway siempre encendido: canales,
planificador, memoria, subagentes y arneses de programación por ACP. Los ficheros del workspace viajan en cada turno;
la memoria es recuerdo, no el registro; el exec por defecto es full, así que el kit fija `ask`; una allowlist solo ve
el ejecutable, así que `git-gate` bloquea el push y las mutaciones de PR; no hay modo plan, así que el plan es un
fichero, una orden permanente y un worktree; las automatizaciones informan y nunca actúan hacia fuera.

**Parte 2, el método:** el flujo de 11 etapas con puertas deterministas y una puerta de salida de cinco
comprobaciones; el orden de herramientas de barato a caro; GSD opcional; la disciplina se transfiere con
`OPENCLAW_ADAPTATION.md` + `openclaw/`; el rastro duradero pasa del transporte al compartir, con identidad por
máquina.

**Parte 3, el grafo:** 507 nodos, 672 aristas, 35 comunidades: primero la historia, sin LLM, consultable desde
OpenClaw con la misma skill.

**La serie termina aquí:** Claude Code → Cursor → Pi → GitHub Copilot → Codex → **OpenClaw**. Seis agentes, el mismo
`SKILL.md`, las mismas puertas, una superficie distinta cada vez. El último trabaja sin ti, que es la mejor prueba de
si el método estaba escrito.

Frase de cierre: *"De chatear con un asistente a un sistema, en cualquier agente, incluso en uno que nunca se
desconecta."*

**Referencias:** <https://docs.openclaw.ai> · <https://github.com/openclaw/openclaw> · CodeGraph
<https://github.com/colbymchenry/codegraph> · Serena <https://github.com/oraios/serena> · graphify
<https://graphify.net>. Verificado el 2026-12-10, OpenClaw 2026.12.7: OpenClaw avanza rápido, conviene volver a
comprobarlo antes de reutilizarlo.
