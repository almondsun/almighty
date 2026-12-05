# Estado del arte: capacidades para Claude Code en Omarchy (2026-12-04)

Este documento resume dos investigaciones hechas con la skill `deep-research`. Las estrellas se contaron con `gh api` y los paquetes se comprobaron con `pacman -Si` y el AUR en la fecha indicada.

La pregunta fue la misma para cada capacidad: **cuál es la mejor herramienta upstream que ha demostrado potenciar a Claude Code en ella**. La popularidad cuenta como señal; la evidencia, como filtro. Lo nativo también compite: si es claramente mejor, la capacidad no necesita módulo.

**Restricciones:**
- coste cero aparte de la suscripción de Claude;
- local primero, aunque se aceptan servicios en la nube gratuitos;
- máquina de referencia: Ryzen 3 5300U, 10 GB de RAM y gráfica integrada AMD, sin CUDA.

## Método de trabajo, contexto, memoria y código

- **Frameworks de método:**
  - Ningún test independiente muestra que Superpowers, ECC, Spec Kit, GSD o BMAD escriban mejor código que Claude Code solo ([Wider Group](https://wider-group.com/blog/which-claude-code-framework)).
  - En comparativas cara a cara, Superpowers fue el más barato y rápido:
    - en una prueba, 40 s y 0,33 $ frente a 217 s de BMAD y 473 s de Spec Kit;
    - en otra, GSD gastó unas 6 veces más tokens ([chaseai.io](https://chaseai.io/blog/gsd-vs-superpowers-vs-claude-code)).
  - Superpowers son 15 skills y un hook que añade unos 800 tokens al iniciar sesión.
  - No conviene apilar dos frameworks.
- **Orquestación:**
  - ruflo (claude-flow) dio un SWE-bench del 84,8 % que no es reproducible ([issue #600](https://github.com/ruvnet/ruflo/issues/600)) y tuvo un fallo de seguridad CVSS 10.
  - `ralph-loop` es un plugin oficial.
- **Eficiencia de contexto:**
  - RTK (89 mil estrellas) comprime la salida de los comandos; un usuario midió −74,6 % ([repo](https://github.com/rtk-ai/rtk)).
  - context-mode (35 mil) la mantiene fuera del contexto.
  - Las palancas mejor documentadas son las nativas, como tool search ([survey](https://docs.jaan.to/docs/research/token-optimization-free-local-open-source-tools/)).
  - Reducir la salida no garantiza una factura menor ([arXiv 2607.12161](https://arxiv.org/pdf/2607.12161)).
- **Memoria:**
  - La memoria nativa (`CLAUDE.md` + memoria automática) es gratis y local.
  - claude-mem (122 mil estrellas) consume la cuota y ha tenido incidentes; en uno se lanzaron 641 procesos en 5 minutos ([ddewhurst](https://ddewhurst.com/blog/claude-mem-vs-auto-memory/)).
- **Código:**
  - Los plugins LSP oficiales dan diagnósticos tras cada edición ([docs](https://code.claude.com/docs/en/plugins/code-intelligence)).
  - Serena y codegraph tienen evidencia contradictoria ([dev.to](https://dev.to/mkarytka/62-fewer-tokens-not-in-my-code-reviewer-testing-codegraph-three-ways-pg7)).
- **Documentación de librerías:** Context7 está en el marketplace oficial; su plan gratuito es de 1000 llamadas al mes ([plans](https://context7.com/plans)).

## Web, navegador e investigación

- **Búsqueda:**
  - Exa quedó primero en [OpenBenchmarks](https://openbenchmarks.com/web-search-for-coding-agents/best-web-search-mcp-for-claude-code) (83,0).
  - En el [Vals Web Search Index](https://vals.ai/benchmarks/web_search) supera a la búsqueda nativa: 48,45 frente a 46,94 con Fable 5.
  - Su MCP alojado funciona sin clave; con clave gratuita da 10 $ de crédito al mes ([pricing](https://exa.ai/pricing)).
  - La búsqueda nativa devuelve solo títulos y URL.
- **Extracción del texto de páginas** ([robertz.co](https://robertz.co/knowledge/computer-science/ai-llm-engineering/web-scraper-extraction-quality/)):

  | Extractor | F1 |
  |---|---|
  | Trafilatura | 0,955 |
  | Crawl4AI | 0,790 |
  | Firecrawl | 0,785 |

- **Investigación profunda:** Claude Code puntuó 0,775 frente a 0,584 de Exa Agent ([AIMultiple](https://aimultiple.com/ai-deep-research)). Aquí lo nativo, con la skill `deep-research`, gana.
- **Navegador:**
  - Las herramientas empatan en fiabilidad ([web-agent-bench](https://github.com/nsosio/web-agent-bench)).
  - `playwright-cli` gasta de 4 a 10 veces menos tokens que Playwright MCP ([Better Stack](https://betterstack.com/community/guides/ai/playwright-cli-vs-mcp-browser/)) y ya viene en el repo de Omarchy.
  - Claude in Chrome sirve para webs con sesión iniciada ([docs](https://code.claude.com/docs/en/chrome)).

## Contenido y multimedia

- **Documentos:**
  - Docling saca 0,93 en tablas frente al 0,59 global de markitdown, que además falla con escaneados ([Nutrient](https://www.nutrient.io/blog/pdf-extraction-benchmark-opendataloader-bench/), [dev.to](https://dev.to/dmaxdev/markitdown-vs-docling-vs-marker-pdf-to-markdown-for-llms-571o)).
  - Marker tiene una licencia de pesos restrictiva.
  - Los modelos de visión punteros de OmniDocBench (unos 96 puntos) necesitan GPU.
- **Generación de documentos:** Typst ocupa 45 MiB frente a los 2,8 GiB de TeX Live completo, y pandoc admite `--pdf-engine=typst`.
- **Datos y diagramas:**
  - duckdb-skills ([DuckDB](https://duckdb.org/2026/09/16/duckdb-skills.html)) y marimo pair ([marimo](https://marimo.io/pair)) son oficiales de cada proyecto.
  - Lo mismo `drawio-mcp` ([jgraph](https://github.com/jgraph/drawio-mcp)).
- **Imágenes:**
  - Nano Banana ya no tiene plan gratuito ([AI Studio](https://aistudio.google.com/docs/pricing)).
  - Cloudflare Workers AI da 10 000 neuronas al día, unas 60-230 imágenes con flux-schnell ([pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/)).
  - En local, la gráfica integrada AMD falla.
- **Vídeo:** Remotion fue más rápido y HyperFrames dio mejor calidad, en una sola prueba ([iart.ai](https://www.iart.ai/blog/hyperframes-vs-remotion)).
- **Voz:**
  - Parakeet tiene un WER de 6,32 frente a 7,44 de Whisper large-v3 y es mucho más rápido ([arXiv](https://arxiv.org/html/2510.06961v2)). Voxtype, que ya viene con Omarchy, lo soporta.
  - Kokoro-82M es la mejor voz que funciona en CPU.

## Sistema, automatización e ingeniería

- **Seguridad:**
  - En modo bypass, un comando que falla dentro del sandbox se reintenta fuera sin preguntar ([sandboxing](https://code.claude.com/docs/en/sandboxing.md)).
  - La documentación recomienda el bypass solo en entornos aislados ([permission modes](https://code.claude.com/docs/en/permission-modes.md)).
  - El sandbox reduce un 84 % las peticiones de permiso ([Anthropic](https://www.anthropic.com/engineering/claude-code-sandboxing)).
- **Control remoto y programación de tareas:**
  - Remote Control y las notificaciones push son nativos ([docs](https://code.claude.com/docs/en/remote-control.md)).
  - También lo son `/loop`, Monitor y las tareas programadas en la nube.
- **Uso:** ccusage (20 mil estrellas, en el AUR) y ccstatusline.
- **Escritorio:**
  - En Linux no hay computer use oficial.
  - Los agentes que hacen clic en la interfaz rinden poco: 6 de 25 tareas de KiCad ([cua.ai](https://cua.ai/blog/inside-linux-computer-use)).
  - Lo preferible es la línea de comandos de cada aplicación.
- **Ingeniería inversa:** Ghidra 12.2 está en `extra`, con pyghidra-mcp para usarlo sin interfaz y GhidraMCP para la interfaz gráfica.
- **Ingeniería:** `kicad-cli` (ERC y DRC en JSON), ngspice, PlatformIO, OpenOCD y `python-control` funcionan por línea de comandos. KiCAD-MCP-Server es opcional.
- **Modelos locales:** no hay evidencia de que ayuden a Claude Code. En la máquina de referencia corren modelos de 2 a 4B a unos 30 tokens/s ([dev.to](https://dev.to/gde/gemma-4-e2b-on-a-laptops-integrated-radeon-gpu-with-llamacpp-vulkan-and-a-speculative-drafter-nif)).

## Catálogo resultante

| Grupo | Capacidades |
|---|---|
| **Por defecto** | Método (superpowers); Web (Exa + Trafilatura); Navegador (`playwright-cli`); Documentos (Docling + skills de Office + Typst/pandoc); Datos (duckdb-skills + marimo pair); Diagramas (drawio-mcp + mermaid-cli); Código (LSP + Context7); Contexto (RTK, a prueba); Voz (Voxtype/Parakeet + Kokoro); Uso (ccusage + ccstatusline); Remoto (Remote Control); Ingeniería (`kicad-cli`, ngspice, PlatformIO, OpenOCD, `python-control`, Octave) |
| **Bajo demanda** | Vídeo, diapositivas, diseño web avanzado, imágenes (Cloudflare), ingeniería inversa, KiCAD-MCP, Ollama, CLI-Anything |
| **Nativo suficiente** | Memoria, investigación profunda, programación de tareas, control remoto |
| **Descartadas** | claude-mem, ruflo, ECC/GSD/BMAD/spec-kit, markitdown, Firecrawl/Crawl4AI, Brave, Nano Banana, MCP de Hyprland, DesktopCommander |
