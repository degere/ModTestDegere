# FASE 1 — Progreso: Modo y progresión

**Fecha:** 2026-02 · **Estado:** ✅ COMPLETADA Y VERIFICADA EN JUEGO
**Fase anterior:** F0 (esqueleto) — ver `docs/DISENO_ROGUELIKE.md` §11

---

## ✅ Lo que se avanzó en esta fase

### 1. Casilla \"Modo Roguelike\" en la pantalla de nueva partida
- Se investigó el mecanismo real de Anomaly 1.5.3 desempaquetando sus scripts
  (`tools/converter.exe -unpack -xdb db/configs/scripts.db0` y `configs.db0`,
  salida en `tools/_unpacked/` — carpeta de trabajo, no versionada).
- Los modos vanilla (ironman, azazel, survival, warfare…) se implementan así:
  - Casillas en `configs/ui/ui_mm_faction_select.xml` (bloque `<options>`),
    cableadas en `scripts/ui_mm_faction_select.script`
    (`InitCheck` + `Register` + `AddCallback` + `OnCheckSet*`).
  - La elección se guarda en `axr_main.config:w_value(\"character_creation\",
    \"new_game_<modo>_mode\", ...)` al pulsar empezar.
- **Implementado**: copiamos vanilla 1.5.3 + parche mínimo:
  - `gamedata/configs/ui/ui_mm_faction_select.xml` (+ variante `_16`):
    casilla `check_roguelike` en la columna izquierda (debajo de \"routes\").
  - `gamedata/scripts/ui_mm_faction_select.script`: init de la casilla,
    callback, handler `OnCheckSetRoguelike` (desmarca azazel/warfare/hardcore,
    que son incompatibles) y guardado en `new_game_roguelike_mode`.
  - Textos `st_cap_check_roguelike` en `string_roguelike.xml` (eng/spa).

### 2. Sistema de XP / niveles 1–50
- `roguelike_core.script`: estado de run con `mode`, `level`, `xp`, `points`;
  `get_raw_state()` e `is_mode_active()`.
- **`roguelike_progression.script`**:
  - XP por eliminar NPCs según facción: bandidos 10, zombis 12, monolito 18,
    stalker/csky 10, freedom/dolg/army/killer 12, renegades 9, greh 14
    (provisional, en F4 va a LTX).
  - Zombis detectados por comunidad `zomb*` (cualquier facción zombificada).
  - Mutantes por clsid (provisional): perro ciego 6, snork 14, babosa 8,
    pseudoperro 12, ogro 40, zombi-monstruo 10; genérico 8 si no hay match.
  - Curva ajustada a petición del jugador: `xp_to_next(n) = 30 · n^1.3`
    (nivel 1→2: 30 XP ≈ 3 bandidos; sube rápido al principio).
  - Tope nivel 50; 1 punto de mejora por nivel (se gastan en F4).

### 3. Anuncios de XP y nivel en el feed de noticias
- Cada eliminación con XP muestra **\"+N XP\"** arriba a la derecha.
- Al subir de nivel: **\"Level up! N\"** (vía `db.actor:give_game_news`,
  con `show_time` en **milisegundos** — lección aprendida).
- **Verificado en juego**: \"Run iniciada. Nivel 1. Semilla: 962971392\" →
  \"+10 XP\" ×3 → \"Level up! 2\". ✅

### 4. Barra de XP en el inventario (vista rápida)
- `configs/ui/ui_inventory.xml` (+`_16`) y `scripts/ui_inventory.script`:
  línea de texto `roguelike_xp` sobre el dinero en la ventana del jugador
  (mismo estilo que \"Stalker / Loner / RU\"), actualizada en `UpdateCharacter`.
- Oculta si el modo no está activo. El panel completo con nivel se pasa al
  **PDA en F2** (más editable); esta línea queda como vista rápida.

### 5. Ciclo de run y persistencia
- `roguelike_run.script`: muerte del actor (npc_on_death_callback +
  actor_on_net_destroy + on_before_level_changing) incrementa intento;
  estado en `m_data.roguelike` (seed/mode/level/xp/points/attempt).
- Lección clave de Lua 5.1 del motor: **el autosave inicial se crea antes de
  que corra `on_game_load`**, así que guardaba seed 0 y sin modo. Fix: el
  modo se fija también en el camino \"sin datos\" y seed 0 se trata como
  partida nueva.
- Otros fixes de Lua 5.1: `~` no existe (usar `~=` / `math.fmod`), `...` no
  usable en closures anidadas (capturar con `{...}` + unpack), indexar
  módulos fuera de pcall puede romper la partida.

### 6. Debug F8 y capacidad de carga
- `roguelike_debug.script`: F8 spawnea 3 `sim_default_bandit_1` cerca
  (temporal hasta F6). `roguelike_mod.ltx` con `debug = true`.
- `gamedata/configs/creatures/actor.ltx` (vanilla + 1 cambio):
  `max_walk_weight` 100 → 150 kg.
- Logging del mod via `printf` → log del motor `appdata/logs/xray_*.log`
  con prefijo `[roguelike]`.

### 7. Instalación
- `tools/install.ps1 -GamePath \"D:\\Anomaly-1.5.3-Full.2\"` — idempotente,
  copia `gamedata` + manifiesto `.roguelike_installed`.
- **Regla operativa**: si el juego está abierto, los cambios NO aplican hasta
  cerrarlo por completo (el motor carga los `.script` en memoria al iniciar).
  Instalar → cerrar juego → abrir → probar.

---

## 🎮 Prueba en juego (superada)

1. Partida nueva con casilla → noticia \"Run iniciada. Nivel 1. Semilla: ≠0\". ✅
2. F8 → 3 bandidos → cada muerte muestra \"+10 XP\". ✅
3. A los 30 XP → \"Level up! 2\". ✅
4. Pendiente de re-verificar tras cada cambio: guardar/cargar conserva
   nivel y XP; partida normal sin casilla no activa nada.

---

## ⚠️ Riesgos conocidos

- **Sobrescribimos 6 ficheros vanilla** (2 XML de menú, 1 script de menú,
  2 XML de inventario, 1 script de inventario, `actor.ltx`): cualquier otro
  addon que los toque entrará en conflicto. Alternativa futura: DLTX/merging.
- Cifras de XP y curva provisionales (en F4 se externalizan a LTX).
- La detección de mutantes por clsid cubre los habituales; mutantes raros
  caen en el valor genérico (8 XP).

---

## 📋 Lo que falta (siguientes fases)
- **F2 — Metagame**: roster de personajes (pistola/escopeta/rifle), XP total
  acumulada, árbol de perks únicos, persistencia fuera de los guardados
  (tipo MCM en `$app_data_root$`), **panel de nivel/XP en el PDA**.
- **F3 — Loot**: tablas y drops por muerte.
- **F4 — Perks y resistencias**: gastar puntos, resistencias, huecos de
  artefacto + cifras de XP a LTX.
- **F5 — Chips de arma** (máx. 10/arma, sustituyen árboles vanilla).
- **F6 — Spawner** de población continua por facción/nivel (mutantes
  incluidos: más spawns, los pequeños menos letales).
- **F7 — Mundo**: minijefes que desbloquean zonas + puntos de comercio.
- **F8 — Endgame**: horda de Chernóbil y jefe final (~20 headshots, editable).
- **F9 — Pulido**: balance, UI final, empaquetado addon.

### Cambios propuestos respecto al diseño
- La vista de nivel pasa del inventario al **PDA** (decisión del jugador;
  la barra del inventario queda como vista rápida o se retira).
- La casilla de roguelike desmarca azazel/warfare/hardcore (incompatibles
  con el modo por su filosofía de guardado), pero **permite** story/routes.
- Los anuncios de XP/nivel usan `give_game_news` (feed de noticias con
  icono), no `actor_menu.set_msg`.
