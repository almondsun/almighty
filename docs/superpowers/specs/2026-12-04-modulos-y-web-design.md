# Diseño: estructura de módulos y módulo Web

## Contexto

Almighty (`almondsun/almighty`, clonado en `~/.local/share/almighty`) es el único origen de la configuración de Claude Code. Su primer commit instala:
- el bypass;
- el sudo sin contraseña (vía `omarchy sudo passwordless permanent`);
- superpowers, de forma provisional, como método de trabajo.

La investigación del estado del arte produjo un catálogo de módulos (al final de este documento). El usuario pidió **no hacerlo todo de golpe**: se construye un módulo por etapa, cada una con su ciclo de diseño, plan, construcción y verificación, y su aprobación antes de pasar a la siguiente.

Esta primera etapa fija **cómo es un módulo** y construye el primero, **Web**. El usuario eligió Web: es pequeño, tiene la evidencia más clara de superar a lo nativo y se usa en casi todas las sesiones.

### Criterios acordados

- **Propósito:** multiplicar al máximo lo que Claude puede hacer.
- **Selección:** la mejor herramienta upstream demostrada. La popularidad es una señal; la evidencia, el filtro. Se usa *en lugar de* lo nativo, no además.
- **Lo nativo también compite:** si una función de Claude Code sin añadidos es claramente mejor, no hace falta módulo. Pasa, por ejemplo, con la memoria y con la investigación profunda.
- **Coste:** cero aparte de la suscripción de Claude.
- **Ubicación:** local primero, no solo local. Valen servicios en la nube gratuitos.
- **Principios del README:** evidencia, upstream primero, minimalismo, modularidad, instalable, y código propio solo como pegamento.

## Enfoques considerados para la estructura de los módulos

| # | Enfoque | Estado |
|---|---|---|
| 1 | Un plugin de Claude por módulo dentro del marketplace del repo | **Elegido por el usuario** |
| 2 | Carpetas con listas y skills enlazadas a mano | Descartado: activar, desactivar y limpiar exigirían lógica propia, que es el camino de agents |
| 3 | Un único plugin con todo | Descartado: es todo o nada y rompe la modularidad y lo bajo demanda |
| 4 | Un repositorio por módulo | Descartado: el mantenimiento choca con el minimalismo |

## Diseño

### Estructura del repo

```
almighty/
├── .claude-plugin/marketplace.json   # marketplace "almighty": lista los módulos
├── install                           # ya existe; se amplía
├── claude/                           # base (ya existe): settings.json, plugins (superpowers)
└── modules/
    └── web/
        ├── .claude-plugin/plugin.json  # plugin "web": nombre + descripción, sin versión
        ├── skills/web/SKILL.md         # cuándo usar Exa, Trafilatura o WebFetch
        ├── plugins                     # "exa claude-plugins-official" (mismo formato que claude/plugins)
        └── uv-tools                    # "trafilatura"
```

### Qué es un módulo

Un módulo es un plugin de Claude con dos listas opcionales a su lado:
- `plugins`: plugins externos que necesita;
- `uv-tools`: herramientas Python.

Los tipos de lista futuros (`packages` para pacman vía `omarchy pkg add`, AUR) se añaden cuando un módulo los necesite. Ahora no.

### Instalación (`install`, ampliado)

Pasos, en este orden:
1. Se mantienen los pasos actuales: sudo, ajustes de Claude y plugins base.
2. Se registra el clon como marketplace local con `claude plugin marketplace add <ruta del clon>` (idempotente).
3. Para cada módulo de `modules/`:
   1. instala los plugins de su lista `plugins`, con la misma lógica que ya existe para `claude/plugins`;
   2. instala cada herramienta de `uv-tools` con `uv tool install` si falta;
   3. instala el propio plugin del módulo (`<módulo>@almighty`) si falta.

Se reutiliza el bucle de plugins actual de `install`, extraído a una función que lee cualquier lista.

### Actualización

Actualizar es `git pull` seguido de `install`:
- Como el marketplace es una ruta local, Claude carga los plugins de almighty directamente desde el clon, así que los cambios en las skills llegan con el `git pull`.
- `install` añade lo que falte.

La fila **Update → Almighty** del menú de Omarchy y el hook `post-update` quedan para una etapa posterior propia.

### Módulo Web

- **Exa:** el plugin oficial `exa@claude-plugins-official`. Usa el servidor alojado `https://mcp.exa.ai/mcp`, sin clave (plan gratuito), e incluye las skills de Exa. Evidencia:
  - primero en OpenBenchmarks (83);
  - supera a la búsqueda nativa en el Vals Web Search Index;
  - devuelve contenido de las páginas, no solo títulos.
- **Trafilatura:** `uv tool install trafilatura` (uv viene con Omarchy por pacman). Evidencia: la mejor extracción medida (F1 0,955 frente a unos 0,79 de Firecrawl y Crawl4AI), local y sin navegador.
- **Skill `web` de almighty:** corta. Reparte el trabajo así:
  - Exa para buscar e investigar;
  - `trafilatura -u URL` cuando hace falta el texto completo de una página concreta;
  - WebFetch para una pregunta rápida sobre una página;
  - `deep-research` para investigación de varias fuentes.

  También explica qué hacer si Exa alcanza su límite gratuito: volver a WebSearch.

### Lo que no entra en esta etapa

- el menú de Omarchy;
- las migraciones;
- el mecanismo para módulos bajo demanda;
- los demás módulos del catálogo;
- la seguridad (bypass frente a auto mode y sandbox).

### Documentación

Ubicación de los documentos:
- este diseño se guarda en el repo como `docs/superpowers/specs/2026-12-04-modulos-y-web-design.md`;
- las notas de las dos investigaciones van a `docs/research/`.

Después se escribe el plan de implementación con `superpowers:writing-plans`.

## Verificación

1. Ejecutar `install` dos veces: la segunda no cambia nada.
2. `claude plugin list --json` muestra `exa@claude-plugins-official` y `web@almighty` activos, y `uv tool list` muestra trafilatura.
3. En una sesión nueva:
   - una búsqueda con la herramienta de Exa devuelve resultados sin clave;
   - `trafilatura -u <url>` devuelve el texto completo de un artículo;
   - la skill `web` aparece en la lista de skills.
4. Repetir `install` con un `CLAUDE_CONFIG_DIR` vacío: queda todo instalado desde cero.
5. `claude plugin disable web@almighty` y luego `enable`: el módulo se apaga y se enciende con los comandos nativos.
6. Cambiar una línea de la skill en el clon y abrir una sesión nueva: el cambio se ve sin reinstalar, lo que confirma que la actualización es `git pull`.

