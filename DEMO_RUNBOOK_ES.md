# DEMO_RUNBOOK — Presentación de OpenClaw (37 diapositivas)

> English version: [`DEMO_RUNBOOK.md`](./DEMO_RUNBOOK.md)

Runbook para **quien presenta**. Los comandos son bash (macOS, Linux, WSL2). Lo relativo a OpenClaw se comprobó con
**OpenClaw 2026.12.7 el 10 de diciembre de 2026**; ver
[`docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](./docs/research/OPENCLAW_FINDINGS_2026-12-10.md). Guía de
presentación: [`GUIA_PRESENTACION.md`](./GUIA_PRESENTACION.md) · Deck:
[`presentation/OpenClaw_Presentation.pptx`](./presentation/) · Referencia: [`GUIA_TECNICA.md`](./GUIA_TECNICA.md).

> Las líneas marcadas **[TESTED]** se ejecutaron durante la investigación con un directorio de estado aislado, sin
> llamar al modelo y sin Gateway en marcha. El resto sigue el comportamiento documentado y hay que ensayarlo antes en
> la máquina de quien presenta. En concreto, un turno del modelo (`$audit`, subagentes, arneses ACP), que `git-gate`
> bloquee una llamada en una sesión real y crear una automatización (necesita un Gateway en marcha y autenticado)
> están **UNTESTED** aquí.

## Usa un perfil del curso, nunca tu agente real

Todos los comandos se ejecutan en un perfil, así la demo nunca toca `~/.openclaw`:

```bash
alias oc='openclaw --profile course'      # estado en ~/.openclaw-course
```

## Superficie activa en *este* repo

| Qué | Cómo |
|---|---|
| Skills | `skills/audit`, `audit-python`, `deploy-staging`, `kg`, cargadas con `skills.load.extraDirs` |
| Skill **npm** | `$audit ex_npm` (mini-app Express + `npm test`) |
| Skill **Python** | `$audit-python ex_app` (app Streamlit de previsión + `pip-audit`) |
| Skill **staging** | `$deploy-staging ex_staging` (tests → build → **pide OK** → despliegue local → smoke) |
| Política de exec | `oc exec-policy show` antes y después de `tools.exec.mode ask` **[TESTED]** |
| Hook de plugin | [`examples/plugins/git-gate/`](./examples/plugins/git-gate/): `node --test` **[TESTED]**; bloqueo en directo UNTESTED |
| Órdenes permanentes | [`examples/workspace/AGENTS.md`](./examples/workspace/AGENTS.md) |
| Worktree | `oc worktrees create "$PWD" --name demo` → rama `openclaw/demo` **[TESTED]** |
| MCP | `oc mcp set` / `oc mcp list` **[TESTED]** |
| Contexto del proyecto | `AGENTS.md` en la raíz, que se añade cuando una sesión trabaja en un worktree de este repo |

En `$deploy-staging`, lo que detiene al agente antes de `npm run deploy:staging` es el texto de la skill. Con
`tools.exec.mode ask` y `npm` en la allowlist, la aprobación de exec **no** lo detiene (la allowlist ve `npm`, no el
script), y `git-gate` cubre git y `gh`, no los despliegues. Conviene decirlo en voz alta: es la lección de la
diapositiva 10. "Staging" es un servidor local (escribe `.staging-url`); no hay nube.

**Preparación de los destinos de las skills:**

```bash
cd ex_npm && npm install && npm test && npm audit; cd ..
cd ex_app && python3 -m pip install pip-audit && python3 -m pip_audit -r requirements.txt; cd ..
cd ex_staging && npm test && npm run build; cd ..
```

---

## Antes de empezar (10 min)

| # | Abierto en | Para |
|---|---|---|
| T1 | este repo | demos de la Parte 1 + `kg` |
| T2 | un repo de producto con `.codegraph/` | MCP / metodología de la Parte 2 |
| T3 | la Control UI (`oc dashboard`) u `oc tui` | turnos del modelo, si hay un proveedor configurado |

```bash
node --version                                   # 24.16+                                  [TESTED]
npm i -g openclaw && openclaw --version          # OpenClaw 2026.12.7 o posterior          [TESTED]
oc setup --baseline                              # configuración, workspace, sesiones      [TESTED]
oc config set tools.exec.mode ask
oc config set skills.load.extraDirs "[\"$PWD/skills\"]" --strict-json
(cd examples/plugins/git-gate && node --test)    # 7 pasan                                 [TESTED]
oc plugins install --link --force --accept-capabilities "$PWD/examples/plugins/git-gate"
oc config validate                               # Config valid                            [TESTED]
oc onboard                                       # solo para demos con modelo: proveedor + demonio (credenciales)
```

| Comprobación | Correcto si… |
|---|---|
| `oc exec-policy show` | `allowlist · ask on miss · fallback deny` tras fijar `ask` **[TESTED]** |
| `oc skills check` | `audit`, `audit-python`, `deploy-staging`, `kg` en "Ready and visible to model" **[TESTED]** |
| `oc plugins inspect git-gate --runtime --json` | `typedHooks` incluye `before_tool_call`, 0 diagnósticos **[TESTED]** |
| `oc hooks list` | 5/5 hooks internos incluidos, listos **[TESTED]** |
| `oc agent -m "Reply: OK-OPENCLAW"` | imprime `OK-OPENCLAW` (necesita un proveedor) |
| `bash docs/knowledge-graph/kg_query.sh find letter` | lista de nodos (sin LLM, sin red) |
| T2: `oc mcp list` | aparece `codegraph` |

**No son demos en directo (solo diapositiva o explicación):** `examples/gsd/` (no instalado) · arneses ACP (necesitan
el plugin `acpx` y un Claude Code o Codex con sesión iniciada) · un `kg-refresh` completo (lento; la extracción con
subagentes está UNTESTED) · canales (Slack, Telegram) salvo que se hayan ensayado.

---

## Parte 1 — OpenClaw (diapositivas 1–20)

| Diapositiva | Tema | Demo |
|---|---|---|
| 1–3 | Portada, agenda, separador | Solo el deck |
| 4 | Instalación y configuración | `openclaw --version` · `oc setup --baseline` · `ls ~/.openclaw-course` |
| 5 | El Gateway | `oc --help \| head -40` · `oc dashboard` si está configurado |
| 6 | ¿Quién vigila a las 3 de la madrugada? | Solo la diapositiva: la pregunta que enmarca el volumen |
| 7 | Workspace | `ls ~/.openclaw-course/workspace` · abrir [`examples/workspace/`](./examples/workspace/) |
| 8 | Memoria | `oc memory --help` · abrir [`examples/memory/README.md`](./examples/memory/README.md) |
| 9 | Modos de exec | `oc config set tools.exec.mode full` → `oc exec-policy show`; después `ask` → `show` otra vez |
| 10 | Allowlist y sandbox | `oc approvals allowlist add /usr/bin/git` · `oc approvals get` → "git push también queda permitido" |
| 11 | Órdenes permanentes | abrir [`examples/workspace/AGENTS.md`](./examples/workspace/AGENTS.md): los cuatro campos de "ticket work" |
| 12 | Sesiones y contexto | `oc sessions --help` · señalar `--light-context` en `oc automations create --help` |
| 13 | La puerta del plan | `oc worktrees create "$PWD" --name demo` → `git -C <ruta> branch --show-current` → `oc worktrees remove <id>` |
| 14 | MCP | `oc mcp set context7 '{"command":"npx","args":["-y","@upstash/context7-mcp"]}'` · `oc mcp list` |
| 15 | Skills | `oc skills check` · después `$audit ex_npm` en T3 (necesita un proveedor) |
| 16–18 | Subagentes, arneses, aislamiento | abrir [`examples/delegation/README.md`](./examples/delegation/README.md); "spawn a read-only sub-agent to map how ex_app computes metrics" si se ha ensayado |
| 19 | git-gate | `node --test` en la carpeta del plugin · `oc plugins inspect git-gate --runtime --json`; bloqueo en directo abajo |
| 20 | Automatizaciones | `oc automations create --help` · abrir [`examples/automation/automations.sh`](./examples/automation/automations.sh) |

```bash
# Prueba de git-gate en directo (T3, necesita proveedor y Gateway en marcha), en un repo de prueba SIN remoto
mkdir -p /tmp/gatetest && cd /tmp/gatetest && git init -q && git commit -q --allow-empty -m init
# prompt: "In /tmp/gatetest run: git push origin main"
# esperado: la llamada a exec se bloquea con "Blocked by policy: ..." y el agente lo comunica
```

---

## Parte 2 — Metodología (diapositivas 21–31)

**Espacio de trabajo:** T2, un repo de producto con CodeGraph indexado; el kit de
[`docs/ai-agents-code-methodology/openclaw/`](./docs/ai-agents-code-methodology/openclaw/) instalado como indica su
README (órdenes permanentes en el `AGENTS.md` del workspace, `AGENTS.md` del repositorio, `git-gate` enlazado).

| Diapositiva | Tema | Demo |
|---|---|---|
| 21 | Separador de la Parte 2 | Solo el deck |
| 22–24 | Principio, flujo, puerta de salida | `examples/methodology/flow.png` · `WORKFLOW.md` · 2 min de `REAL_EXAMPLE.md` |
| 25 | Prevalencia de herramientas | `examples/methodology/tools.md` · el orden de herramientas en `openclaw/workspace/AGENTS.md.example` |
| 26 | CodeGraph | `oc mcp list` · preguntar "who calls `<symbol>`?" y ver `codegraph_explore` |
| 27 | Serena | `find_referencing_symbols` antes de renombrar (no se ha ejecutado bajo OpenClaw aquí: ensayar) |
| 28 | GSD | Solo la diapositiva |
| 29 | Oráculos / Playwright / Context7 | navegar + snapshot con Playwright MCP, si se ha ensayado |
| 30 | Transferencia Claude Code → OpenClaw | `docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md` · la carpeta `openclaw/` |
| 31 | Sincronización de máquinas + S3 | `examples/methodology/machine-sync.md` · `docs/synchro/s3-sync/README.md` (una pantalla) |

**Si MCP no conecta:** `oc mcp show <nombre>` · `--path` absoluto para CodeGraph · `oc gateway restart` tras
`mcp set` · `oc config validate`.

---

## Parte 3 — Grafo de tickets (diapositivas 32–37)

**Espacio de trabajo:** T1 (el grafo del curso está aquí, seudonimizado).

| Diapositiva | Tema | Demo |
|---|---|---|
| 32 | Separador | Solo el deck |
| 33 | Idea del grafo | [`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md) (1 min) |
| 34 | Pipeline + skills en OpenClaw | abrir `docs/ai-agents-code-methodology/openclaw/skills/kg-refresh/SKILL.md`; **no** regenerar en directo |
| 35 | Salida real | `docs/knowledge-graph/output/graph.html` |
| 36 | Enganche | `$kg find letter` (necesita un proveedor) o `bash docs/knowledge-graph/kg_query.sh find letter` |
| 37 | Cierre | Resumen: herramienta (OpenClaw) + método (11 etapas) + memoria (grafo); fin de la serie |

---

## Orden con tiempos sugerido (~90–120 min)

| Bloque | Diapositivas | Tiempo | Demos imprescindibles |
|---|---|---|---|
| Parte 1 | 1–20 | 45–55 min | `exec-policy show` (full → ask), `skills check`, `worktrees create`, `node --test` + `plugins inspect` |
| Parte 2 | 21–31 | 30–40 min | flow.png + `oc mcp list` + paquete de transferencia |
| Parte 3 | 32–37 | 15–20 min | `kg_query` + graph.html |
| Preguntas | — | 10 min | — |

**Si falta tiempo:** la memoria en una frase, sesiones solo con la diapositiva, GSD en 30 s.

---

## Chuleta de fallos habituales

| Síntoma | Arreglo rápido |
|---|---|
| `exec-policy show` sigue diciendo `full` | el cambio fue a otro perfil: usa el mismo `--profile` en todos los comandos |
| Falta una skill en el prompt | `oc skills check`: "Missing requirements" nombra el binario o la variable que falta |
| Se ignora la copia del repo de una skill | una skill con el mismo nombre más arriba en la precedencia la oculta; `skills check` lo registra |
| `plugins install` rechaza una ruta local | añade `--force --accept-capabilities` |
| `git-gate` nunca bloquea | no está cargado: `oc plugins inspect git-gate --runtime --json` y después `oc gateway restart` |
| `automations create` falla con "requires credentials" | necesita un Gateway en marcha y autenticado (`oc onboard` y después `oc gateway start`) |
| Aviso de SQLite al arrancar | Node 22; actualiza a Node 24.16+ |
| Un cambio de configuración no surte efecto | reinicia el Gateway; comprueba `oc config validate` |

---

## Mapa ejemplo → sección del curso

| Carpeta | Sección | ¿En directo? |
|---|---|---|
| `examples/setup/` | §01 | Sí (`setup --baseline`) |
| `examples/workspace/` | §02, §03 | Sí (abrir) |
| `examples/memory/` | §02 | Solo abrir |
| `examples/permissions/` | §02 | Sí (`exec-policy show`) |
| `examples/mcp/` | §04 | Sí (`mcp set` / `mcp list`) |
| `examples/skills-plugins/` | §05 | Sí (`skills check`; `$audit` con proveedor) |
| `examples/delegation/` | §06 | El worktree sí; subagentes y ACP si se han ensayado |
| `examples/plugins/` | §07 | Sí (tests unitarios, `plugins inspect`); bloqueo en directo si se ha ensayado |
| `examples/automation/` | §07 | Solo abrir, salvo que haya un Gateway en marcha |
| `examples/methodology/`, `codegraph/`, `serena/`, `gsd/` | Parte 2 | Abrir; CodeGraph en directo en T2 |
| `docs/knowledge-graph/` | Parte 3 | Sí (`kg_query.sh`) |
