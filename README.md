# almighty

Infraestructura modular que convierte un computador con [Omarchy](https://omarchy.org) en una estación de trabajo de IA de propósito general. Con ella, Claude Code aprovecha los recursos de la máquina y el estado del arte para resolver problemas de cualquier disciplina.

Almighty es el único origen de la configuración de Claude Code. Todo lo que Claude necesita sale de este repositorio y se aplica desde aquí, sin ajustes manuales.

## Instalación

1. Instalar Omarchy.
2. Instalar Claude Code.
3. Clonar el repo:
   ```bash
   git clone https://github.com/almondsun/almighty ~/.local/share/almighty
   ```
4. Ejecutar la instalación:
   ```bash
   ~/.local/share/almighty/install
   ```

Se puede volver a ejecutar en cualquier momento: solo cambia lo que falta.

## Qué configura hoy

- **Sudo sin contraseña**, con el comando oficial `omarchy sudo passwordless permanent`.
- **Modo bypass de Claude Code.** No pide permisos (`claude/settings.json`, que se combina con `~/.claude/settings.json` sin sobrescribirlo).
- **Plugins de Claude Code** listados en `claude/plugins`. Por ahora solo [superpowers](https://github.com/obra/superpowers), de forma provisional, como método para construir almighty.
- **Módulos** de `modules/`. Cada uno es un plugin de Claude dentro del marketplace `almighty` (este repo), con dos listas opcionales: `plugins` (plugins externos que necesita) y `uv-tools` (herramientas Python). Se activa o desactiva con `claude plugin enable|disable <módulo>@almighty`.
  - **web:** búsqueda con [Exa](https://exa.ai) (plugin oficial; la primera vez hay que iniciar sesión con una cuenta gratuita de Exa: `/mcp` → `exa` → Authenticate) y texto completo de páginas con [Trafilatura](https://github.com/adbar/trafilatura).

## Actualizar

```bash
git -C ~/.local/share/almighty pull && ~/.local/share/almighty/install
```

Claude carga los módulos directamente desde el clon, así que los cambios llegan con el `git pull`. `install` añade lo que falte.

## Principios

| Principio | En la práctica |
|---|---|
| Basado en evidencia | Cada herramienta se elige tras investigar alternativas, con evidencia documental, técnica y funcional. |
| Upstream primero | Herramientas oficiales, interfaces nativas y procedimientos que mantienen sus propios desarrolladores. Sin forks, parches ni intermediarios. |
| Local primero, coste cero | Procesamiento local; lo único que se paga es la suscripción de Claude Code. |
| Minimalismo | Máxima capacidad con la menor redundancia y complejidad posibles. |
| Modularidad | Cada componente es independiente y sustituible. |
| Instalable | Funciona en cualquier máquina con Omarchy. |

**Almighty se usa, no se mantiene.** El código propio es solo pegamento: scripts pequeños, idempotentes y legibles. Nada de reconciliadores, registros ni máquinas de estado propias; las versiones las gestionan sus dueños (pacman, mise, uv, el sistema de plugins de Claude Code). Si un módulo necesita más de unas decenas de líneas propias, la herramienta elegida no es la correcta.
