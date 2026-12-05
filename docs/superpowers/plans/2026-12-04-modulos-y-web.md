# Estructura de módulos y módulo Web: plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Que el repo sea un marketplace de Claude con un plugin por módulo, y que `install` instale el primer módulo, Web (Exa + Trafilatura + la skill `web`).

**Architecture:**
- El repo se registra como marketplace local llamado `almighty`.
- Cada carpeta `modules/<nombre>/` es un plugin. Puede tener al lado dos listas de texto:
  - `plugins`: plugins externos, una línea `<plugin> <owner/repo del marketplace>`;
  - `uv-tools`: herramientas Python, una por línea.
- `install` recorre los módulos e instala lo que falte. Todo en bash, idempotente y sin estado propio.

**Tech Stack:** bash, jq, CLI `claude plugin`, uv (paquete de pacman en Omarchy).

**Spec:** `docs/superpowers/specs/2026-12-04-modulos-y-web-design.md`

## Global Constraints

- **Coste cero aparte de la suscripción de Claude.** Exa se usa sin clave.
- **Código propio = solo pegamento:** scripts pequeños, idempotentes y legibles. Sin registros ni estado propio.
- **El marketplace se llama `almighty`** y se registra desde la ruta del clon que resuelve `install`. Nunca una ruta fija.
- **Los plugins de almighty no llevan `version`**: el marketplace local los carga desde el clon.
- **Los mensajes de `install` van en español**, con el estilo actual (`==> Paso`, `<cosa>: ya instalado.`).
- **Las listas aceptan líneas vacías y comentarios con `#`.**

## Review Focus

1. **Segunda ejecución de `install`:** el marketplace ya registrado, los plugins y las herramientas ya instalados no deben dar error ni cambiar nada. Lo comprueba el test de la Tarea 2.
2. **Clon en una ruta distinta de `~/.local/share/almighty`:** el marketplace debe registrarse con la ruta real. El test de la Tarea 2 ejecuta `install` desde una copia en un directorio temporal.
3. **Módulo sin `plugins` o sin `uv-tools`:** se salta la lista que falta sin error. El test de la Tarea 2 incluye un módulo de prueba sin listas.
4. **Listas con comentarios y líneas vacías:** se ignoran. La lista `plugins` de Web lleva un comentario, y el test pasa por ella.
5. **Exa sin red o en su límite gratuito:** la skill `web` debe indicar que se vuelva a WebSearch y WebFetch. Lo comprueba la Tarea 1 (grep en la skill).

---

### Task 1: Marketplace y plugin del módulo Web

**Files:**
- Create: `.claude-plugin/marketplace.json`
- Create: `modules/web/.claude-plugin/plugin.json`
- Create: `modules/web/skills/web/SKILL.md`
- Create: `modules/web/plugins`
- Create: `modules/web/uv-tools`
- Test: `tests/test-manifests`

**Interfaces:**
- **Produces:**
  - el marketplace `almighty` con la entrada `{"name": "web", "source": "./modules/web"}`;
  - el plugin `web`;
  - las listas `modules/web/plugins` (`exa anthropics/claude-plugins-official`) y `modules/web/uv-tools` (`trafilatura`), que lee la Tarea 2.

- [ ] **Step 1: Escribir el test que falla, `tests/test-manifests`** (bash, ejecutable, `set -euo pipefail`). Debe:
  - ejecutar `claude plugin validate "$repo"` y `claude plugin validate "$repo/modules/web"`, ambos con salida 0;
  - comprobar con jq que `.name == "almighty"` y que existe un plugin `web` con `source == "./modules/web"`;
  - comprobar con jq que `modules/web/.claude-plugin/plugin.json` no tiene `version`;
  - comprobar que `SKILL.md` tiene frontmatter con `name: web` y `description:`;
  - comprobar que `SKILL.md` menciona `trafilatura`, `WebFetch` y `WebSearch` (punto 5 de Review Focus).

  Al terminar imprime `OK`.

- [ ] **Step 2: Ejecutarlo y ver que falla.** Comando: `tests/test-manifests`. Debe fallar porque no existe `.claude-plugin/marketplace.json`.

- [ ] **Step 3: Crear los manifiestos y las listas.**
  - **`marketplace.json`:** `name` es `almighty`; `owner.name` es `Martín Ramírez Espinosa`; `plugins` tiene una sola entrada, `web`, con `source` `./modules/web` y una descripción breve.
  - **`plugin.json`:** `name` es `web`; la `description` es «Búsqueda y lectura web: Exa para buscar, Trafilatura para el texto completo de páginas». Sin `version`.
  - **`plugins`:**
    ```
    # Plugins externos del módulo: <plugin> <owner/repo del marketplace>
    exa anthropics/claude-plugins-official
    ```
  - **`uv-tools`:**
    ```
    trafilatura
    ```

- [ ] **Step 4: Escribir `SKILL.md`**, de unas 30 líneas como máximo.
  - **Frontmatter:** `name: web`, más una `description` que active la skill al buscar en internet, investigar o leer páginas web.
  - **Reparto del trabajo:**
    - herramientas de Exa (`web_search_exa` y similares) para buscar e investigar, porque devuelven contenido, no solo títulos;
    - `trafilatura -u <URL>` (con `--output-format markdown` si conviene) para el texto completo de una página concreta;
    - WebFetch para una pregunta rápida sobre una página;
    - `playwright-cli` para páginas que necesitan JavaScript;
    - la skill `deep-research` para investigar con varias fuentes.
  - **Si Exa falla o alcanza el límite gratuito:** usar WebSearch y WebFetch.

- [ ] **Step 5: Ejecutar `tests/test-manifests` y comprobar que imprime `OK`.**

- [ ] **Step 6: Commit.**
  ```bash
  git add .claude-plugin modules tests/test-manifests
  git commit -m "feat(web): add almighty marketplace and web module plugin"
  ```

### Task 2: `install` instala módulos

**Files:**
- Modify: `install`. El bucle de plugins actual se convierte en la función `install_plugins`. Se añaden los pasos del marketplace y de los módulos.
- Modify: `README.md`. En «Qué configura hoy» se añaden una línea sobre los módulos y otra sobre Web, más una sección corta «Actualizar»: `git -C ~/.local/share/almighty pull && ~/.local/share/almighty/install`.
- Test: `tests/test-install`

**Interfaces:**
- **Consumes:** las listas y el marketplace de la Tarea 1.
- **Produces:** las funciones de `install`:
  - `install_plugins <archivo>`: lee líneas `<plugin> <marketplace>` y ejecuta `claude plugin install "$plugin" --marketplace "$marketplace" --scope user` si `<plugin>@` no aparece en `claude plugin list --json`;
  - `install_uv_tools <archivo>`: ejecuta `uv tool install <herramienta>` si no aparece en `uv tool list`.

  Las dos devuelven 0 sin hacer nada si el archivo no existe, y saltan las líneas vacías y las que empiezan por `#`.

- [ ] **Step 1: Escribir el test que falla, `tests/test-install`** (bash, ejecutable).
  1. **Preparación:**
     - copia el repo con `git ls-files` + `cp --parents` a `tmp/repo`, con `tmp` creado por `mktemp -d` y borrado al salir con `trap`;
     - añade allí un módulo de prueba `modules/empty/` con solo `.claude-plugin/plugin.json` (`{"name":"empty"}`) y su entrada en `marketplace.json` (punto 3 de Review Focus);
     - exporta `CLAUDE_CONFIG_DIR=$tmp/claude`, `UV_TOOL_DIR=$tmp/uv-tools` y `UV_TOOL_BIN_DIR=$tmp/bin`.
  2. **Primera ejecución** de `$tmp/repo/install </dev/null`. Comprueba:
     - `claude plugin list --json` contiene `superpowers@claude-plugins-official`, `exa@claude-plugins-official`, `web@almighty` y `empty@almighty`, todos con `enabled == true`;
     - `uv tool list` contiene `trafilatura`;
     - `claude plugin marketplace list --json` tiene `almighty` con la ruta `$tmp/repo` (punto 2 de Review Focus).
  3. **Segunda ejecución.** Comprueba:
     - termina con salida 0;
     - la salida contiene `web: ya instalado.`, `exa: ya instalado.` y `trafilatura: ya instalado.`;
     - `settings.json` es idéntico byte a byte al de la primera ejecución (punto 1 de Review Focus).

  Al terminar imprime `OK`.

- [ ] **Step 2: Ejecutarlo y ver que falla.** Comando: `tests/test-install`. Debe fallar porque falta `web@almighty`.

- [ ] **Step 3: Implementar en `install`.**
  1. Extraer el bucle actual a `install_plugins` y llamarlo con `claude/plugins`.
  2. Nuevo paso `==> Marketplace de almighty`: `claude plugin marketplace add "$ALMIGHTY_PATH"`, que ya es idempotente (comprobado: devuelve 0 si ya existe).
  3. Nuevo paso `==> Módulos`: para cada `"$ALMIGHTY_PATH"/modules/*/` con `.claude-plugin/plugin.json`, en este orden:
     1. `install_plugins <módulo>/plugins`;
     2. `install_uv_tools <módulo>/uv-tools`;
     3. instalar `<nombre>@almighty` si falta. El nombre se lee con jq del `plugin.json`.

  Todos los mensajes siguen el formato `<cosa>: ya instalado.`.

- [ ] **Step 4: Ejecutar `tests/test-install` y comprobar que imprime `OK`.** Ejecutar también `tests/test-manifests`, que debe seguir en `OK`.

- [ ] **Step 5: Actualizar `README.md`** como se indica arriba.

- [ ] **Step 6: Commit.**
  ```bash
  git add install README.md tests/test-install
  git commit -m "feat(install): install modules from the almighty marketplace"
  ```

### Task 3: Verificación real en esta máquina y publicación

**Files:** ninguno nuevo. Si una comprobación falla, se corrige en la tarea que corresponda.

- [ ] **Step 1: Instalar en la configuración real.** Ejecutar `~/.local/share/almighty/install` dos veces. La segunda solo debe imprimir `ya instalado`/`ya está activo`.

- [ ] **Step 2: Exa sin clave.** Ejecutar `claude -p "Usa la herramienta de búsqueda de Exa para buscar 'trafilatura python' y dime el título del primer resultado. Si no tienes herramientas de Exa, responde NO-EXA." --output-format text`. Debe devolver un título, no `NO-EXA`.

- [ ] **Step 3: Trafilatura.** Ejecutar `trafilatura -u https://en.wikipedia.org/wiki/Control_theory | head -20`. Debe devolver texto del artículo.

- [ ] **Step 4: La skill se carga.** Ejecutar `claude -p "¿Tienes una skill llamada web? Responde SI o NO y su descripción."`. Debe responder SI.

- [ ] **Step 5: Desactivar y activar el módulo.**
  - Ejecutar `claude plugin disable web@almighty`: `claude plugin list --json` debe mostrar `enabled == false`.
  - Ejecutar `claude plugin enable web@almighty`: vuelve a `true`.

- [ ] **Step 6: La actualización llega sin reinstalar.**
  - Añadir temporalmente la línea `Marca de prueba: almighty-live-check.` a `modules/web/skills/web/SKILL.md`.
  - Ejecutar `claude -p "Lee tu skill web y dime si contiene la marca almighty-live-check. Responde SI o NO."`. Debe responder SI.
  - Revertir con `git checkout modules/web/skills/web/SKILL.md`.

- [ ] **Step 7: Publicar.** `git push`, y comprobar que `git status -sb` muestra `main...origin/main` sin diferencias.
