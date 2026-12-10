# OpenClaw — Un curso en tres partes (presentación + guías)

> **English version:** [`README.md`](./README.md) · [`SPEAKER_GUIDE.md`](./SPEAKER_GUIDE.md) ·
> [`TECHNICAL_GUIDE.md`](./TECHNICAL_GUIDE.md) · [`DEMO_RUNBOOK.md`](./DEMO_RUNBOOK.md). La presentación (`.pptx`) está
> **solo en inglés**.

> **El volumen de OpenClaw de una serie de cursos, y el último.** Mismo curso, mismo método, otra herramienta:
>
> | Volumen | Herramienta | Carpeta |
> |---|---|---|
> | 1 | Claude Code | [`../claude_code_ml_engineer`](https://github.com/olonok69/claude_code_ml_engineer/blob/master/README.md) |
> | 2 | Cursor | [`../cursor_code_ml_engineer`](https://github.com/olonok69/cursor_code_ml_engineer/blob/main/README.md) |
> | 3 | Pi | [`../pi_code_ml_engineer`](https://github.com/olonok69/pi_code_ml_engineer/blob/main/README_ES.md) |
> | 4 | GitHub Copilot | [`../copilot_code_ml_engineer`](https://github.com/olonok69/copilot_code_ml_engineer/blob/main/README_ES.md) |
> | 5 | Codex CLI | [`../codex_code_ml_engineer`](https://github.com/olonok69/codex_code_ml_engineer/blob/main/README_ES.md) |
> | 6 | **OpenClaw** | este repo |
>
> Los enlaces a los volúmenes hermanos suponen que las carpetas están una al lado de la otra.

Material para un **curso o taller** sobre **OpenClaw**, el Gateway de agentes autoalojado y de código abierto (paquete
npm `openclaw`, código en `github.com/openclaw/openclaw`). Una sola presentación (`.pptx`) con **tres partes
diferenciadas**, dos guías escritas, un runbook de demos y ejemplos reales y ejecutables. Dirigido a
**desarrolladores**. Cada afirmación sobre OpenClaw se comprobó con **OpenClaw 2026.12.7 el 10 de diciembre de 2026** y
es trazable a [`docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](./docs/research/OPENCLAW_FINDINGS_2026-12-10.md).

Por qué OpenClaw cierra la serie: los cinco primeros volúmenes adaptan la metodología a una **sesión de programación**
que una persona abre y vigila. OpenClaw es un agente siempre encendido que vive en canales de chat, trabaja con un
calendario y puede arrancar por su cuenta Claude Code o Codex en un worktree. La pregunta deja de ser "¿cómo mantengo
disciplinada esta sesión?" y pasa a ser "¿qué puede hacer este agente cuando nadie mira?". La respuesta es la misma
metodología, escrita como **órdenes permanentes** (standing orders).

- **Parte 1 — OpenClaw:** instalación y el Gateway (canales, Control UI, TUI, `openclaw agent`, `agent exec`) · por qué
  un orquestador cambia la pregunta · el **workspace** (`AGENTS.md`, `SOUL.md`, `USER.md`, `MEMORY.md`) y la memoria ·
  **permisos** (`tools.exec.mode`, por defecto `full` [TESTED]; las allowlists solo miran el ejecutable; sandbox) ·
  **órdenes permanentes** · sesiones y contexto · la puerta del plan sin modo plan (fichero de plan + worktree
  gestionado) · MCP (`openclaw mcp set`) · skills con requisitos (`metadata.openclaw.requires`) y plugins ·
  subagentes, **Claude Code y Codex por ACP**, worktrees gestionados · el **hook del plugin `git-gate`**
  (`before_tool_call`) · automatizaciones.
- **Parte 2 — La metodología (agnóstica):** el flujo real de 11 etapas con puertas · prevalencia de herramientas
  (CodeGraph, Serena, oráculos) · la puerta de salida de cinco comprobaciones · la transferencia, **de Claude Code a
  OpenClaw** ([`OPENCLAW_ADAPTATION.md`](./docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md) + la superficie
  lista para copiar [`openclaw/`](./docs/ai-agents-code-methodology/openclaw/)) · sincronización de máquinas **y el
  registro de ingeniería compartido sobre S3**.
- **Parte 3 — El grafo de conocimiento de tickets:** el mismo caso construido con **graphify**: corpus con manifiesto,
  pipeline `kg-refresh`, consulta `kg` sin LLM y el grafo real (507 nodos · 35 comunidades, seudonimizado). La skill
  `kg` aparece como lista en OpenClaw [TESTED]; `kg-refresh` lanza subagentes en el paso de extracción (UNTESTED con
  graphify).

## Contenido

| Fichero | Qué es |
|---|---|
| [`GUIA_PRESENTACION.md`](./GUIA_PRESENTACION.md) · EN [`SPEAKER_GUIDE.md`](./SPEAKER_GUIDE.md) | Guía de presentación: narrativa por diapositiva, frases de cierre y enlaces al código. |
| [`GUIA_TECNICA.md`](./GUIA_TECNICA.md) · EN [`TECHNICAL_GUIDE.md`](./TECHNICAL_GUIDE.md) | Referencia de implementación para copiar y pegar, secciones 1–16 + la tabla de equivalencias **Claude Code → Codex → OpenClaw**. |
| [`DEMO_RUNBOOK_ES.md`](./DEMO_RUNBOOK_ES.md) · EN [`DEMO_RUNBOOK.md`](./DEMO_RUNBOOK.md) | Chuleta de demos en vivo: preparación, comando por diapositiva, tiempos y fallos habituales. |
| [`presentation/OpenClaw_Presentation.pptx`](./presentation/) | El deck (16:9, 37 diapositivas), con el mismo sistema visual que los demás volúmenes. |
| [`presentation/build_pptx_openclaw.py`](./presentation/build_pptx_openclaw.py) | Generador del deck (regenerable). |
| [`AGENTS.md`](./AGENTS.md) + [`skills/`](./skills/) | La orientación de proyecto de este repo (la ven las sesiones en un worktree) y sus skills activas. |
| [`examples/`](./examples/) | Artefactos reales adaptados a OpenClaw, agrupados por sección del curso. |
| [`docs/`](./docs/) | **Referencia**: el paquete de la metodología (con la adaptación a OpenClaw), el grafo de conocimiento, los runbooks de sincronización y las notas de investigación. |

Los ficheros en inglés usan nombres simples y los cuatro documentos principales tienen copia en castellano, como en
los volúmenes de Pi, Copilot y Codex. El deck y el material de `examples/` y `docs/` están solo en inglés.

## Ejemplos (por sección del curso)

**Parte 1:** [`examples/setup/`](./examples/setup/) (§01) · [`examples/workspace/`](./examples/workspace/) y
[`examples/memory/`](./examples/memory/) (§02–03) · [`examples/permissions/`](./examples/permissions/) (§02) ·
[`examples/mcp/`](./examples/mcp/) (§04) · [`examples/skills-plugins/`](./examples/skills-plugins/) (§05; activas en
[`skills/`](./skills/); destinos de demo [`ex_npm/`](./ex_npm/), [`ex_app/`](./ex_app/),
[`ex_staging/`](./ex_staging/)) · [`examples/delegation/`](./examples/delegation/) (§06) ·
[`examples/plugins/`](./examples/plugins/) y [`examples/automation/`](./examples/automation/) (§07).

**Parte 2:** [`examples/methodology/`](./examples/methodology/) (§08, §11) · [`examples/gsd/`](./examples/gsd/),
[`examples/codegraph/`](./examples/codegraph/) y [`examples/serena/`](./examples/serena/) (§09) ·
[`docs/ai-agents-code-methodology/`](./docs/ai-agents-code-methodology/), con
[`OPENCLAW_ADAPTATION.md`](./docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md) y
[`openclaw/`](./docs/ai-agents-code-methodology/openclaw/) (§10) · **revisión de la metodología 2026-12-06.3**:
[`METHODOLOGY_REVISION.md`](./docs/ai-agents-code-methodology/METHODOLOGY_REVISION.md) ·
[`docs/synchro/`](./docs/synchro/) (§11).

**Parte 3:** [`docs/knowledge-graph/`](./docs/knowledge-graph/) · [`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md) ·
[`presentation/kg_graph.png`](./presentation/).

## Regenerar el deck y los diagramas

```bash
uv run --with python-pptx --with pillow python presentation/build_pptx_openclaw.py   # -> presentation/OpenClaw_Presentation.pptx
uv run --with pillow python examples/methodology/render_flow.py                      # -> examples/methodology/flow.png
uv run --with playwright python presentation/capture_kg_graph.py                     # -> presentation/kg_graph.png
```

## Verificar la superficie OpenClaw sin llamar al modelo

```bash
openclaw --profile course setup --baseline
openclaw --profile course exec-policy show                        # instalación nueva: full, sin preguntas
openclaw --profile course config set tools.exec.mode ask
openclaw --profile course config set skills.load.extraDirs "[\"$PWD/skills\"]" --strict-json
openclaw --profile course skills check                            # las cuatro skills del curso: listas
(cd examples/plugins/git-gate && node --test)                     # 7 pruebas en verde
python3 -m pytest -q examples/methodology/tools/knowledge_capture # incluye el escáner de memoria de OpenClaw
```

## Fuentes

Documentación de OpenClaw <https://docs.openclaw.ai> (también en la carpeta `docs/` del repositorio), código
<https://github.com/openclaw/openclaw> (commit `3c9e8534d`), npm <https://www.npmjs.com/package/openclaw>. **Verificado
el 2026-12-10 con OpenClaw 2026.12.7. OpenClaw publica versiones fechadas, con betas el mismo día: conviene volver a
comprobarlo antes de reutilizarlo.** Marcas: **[TESTED]** (ejecutado en local sin llamar al modelo y sin Gateway en
marcha), **[docs]**, **[source]**, **UNTESTED** (requiere un proveedor de modelos, un Gateway en marcha o un canal),
**NOT DOCUMENTED**. Notas completas:
[`docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](./docs/research/OPENCLAW_FINDINGS_2026-12-10.md).

> Los ejemplos que proceden de un proyecto profesional real están **saneados**: claves de ticket seudonimizadas
> (`TKT-1xx`), nombres de cliente sustituidos (`ClientX`), sin IDs de cuenta, nombres de buckets, correos ni secretos.
