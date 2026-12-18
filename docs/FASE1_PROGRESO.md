# FASE 1 — Progreso: Modo y progresión

**Fecha:** 2026-02 · **Estado:** implementada, pendiente de prueba en juego
**Fase anterior:** F0 (esqueleto) — ver `docs/DISENO_ROGUELIKE.md` §11

---

## ✅ Lo que se avanzó en esta fase

### 1. Casilla "Modo Roguelike" en la pantalla de nueva partida
- Se investigó el mecanismo real de Anomaly 1.5.3 desempaquetando sus scripts
  (`tools/converter.exe -unpack -xdb db/configs/scripts.db0` y `configs.db0`,
  salida en `tools/_unpacked/` — carpeta de trabajo, no versionada).
- Los modos vanilla (ironman, azazel, survival, warfare…) se implementan así:
  - Casillas en `configs/ui/ui_mm_faction_select.xml` (bloque `<options>`),
    cableadas en `scripts/ui_mm_faction_select.script`
    (`InitCheck` + `Register` + `AddCallback` + `OnCheckSet*`).
  - La elección se guarda en `axr_main.config:w_value("character_creation",
    "new_game_<modo>_mode", ...)` al pulsar empezar.
- **Implementado**: copiamos vanilla 1.5.3 + parche mínimo:
  - `gamedata/configs/ui/ui_mm_faction_select.xml` (+ variante `_16`):
    casilla `check_roguelike` en la columna izquierda (debajo de "routes").
  - `gamedata/scripts/ui_mm_faction_select.script`: init de la casilla,
    callback, handler `OnCheckSetRoguelike` (desmarca azazel/warfare/hardcore,
    que son incompatibles) y guardado en `new_game_roguelike_mode`.
  - Textos `st_cap_check_roguelike` en `string_roguelike.xml` (eng/spa).

### 2. Sistema de XP / niveles 1–50
- `roguelike_core.script`: el estado de run ahora incluye `mode`, `level`,
  `xp`, `points`; nuevas funciones `get_raw_state()` e `is_mode_active()`.
- **Nuevo `roguelike_progression.script`**:
  - XP por eliminar NPCs según facción (bandidos 10, zombis 8, monolito 18…,
    provisional).
  - Curva `xp_to_next(nivel) = 100 · nivel^1.5`; tope nivel 50; 1 punto de
    mejora por nivel.
  - Aviso de subida de nivel en pantalla (`actor_menu.set_msg`) con el string
    `roguelike_level_up` (eng/spa).
- `roguelike_bootstrap.script`: el callback `npc_on_death_callback` ahora
  alimenta a progresión (XP) además de al control de muerte del actor.

### 3. El modo se guarda por partida
- En una partida nueva, `roguelike_run.on_game_load` lee la casilla
  (`character_creation.new_game_roguelike_mode`) y marca `state.mode =
  "roguelike"` en el estado persistente de ESA partida (`m_data.roguelike`).
- Todo el mod es inerte en partidas normales (guardado sin `mode`).

### 4. Capacidad de carga base aumentada
- `gamedata/configs/creatures/actor.ltx` (vanilla 1.5.3 + 1 cambio):
  `max_walk_weight` 100 → 150 kg.

### 5. Instalación
- 11 ficheros instalados en el juego (antes 6).
- Sintaxis Lua validada (los 5 scripts, incluido el vanilla parcheado) y XML
  bien formados.

---

## 🎮 Cómo probarlo

1. Arrancar Anomaly → Nueva partida: debe aparecer la casilla
   **"Modo Roguelike"** en las opciones (columna izquierda, 5ª fila).
2. Marcarla y empezar; eliminar 3–4 enemigos debe subir la barra de XP
   (internamente; el aviso aparece al subir de nivel).
3. Guardar/cargar: el nivel y XP deben conservarse.
4. En partida normal (sin casilla), nada del mod debe activarse.

---

## ⚠️ Riesgos y puntos a validar en juego

- **Sobrescribimos 4 ficheros vanilla** (2 XML de UI, 1 script de UI,
  `actor.ltx`): base exacta 1.5.3, pero cualquier otro addon que los toque
  entrará en conflicto. Alternativa futura: DLTX/merging si molesta.
- La XP de facciones y la curva son provisionales (cifras en
  `roguelike_progression.script`; en F4 se externalizan a LTX).
- `actor_menu.set_msg` y `victim:character_community()` son las APIs de las
  que menos certeza tenemos: si el aviso no sale o la XP no llega, mirar el
  log del motor (activar `debug = true` en `roguelike_mod.ltx`).

---

## 📋 Lo que falta (siguientes fases)

- **F2 — Metagame**: roster de personajes (pistola/escopeta/rifle), XP total
  acumulada, árbol de perks únicos, persistencia fuera de los guardados.
- **F3 — Loot**: tablas y drops por muerte.
- **F4 — Perks y resistencias**: efectos reales de los puntos (gastar puntos,
  resistencias, huecos de artefacto) + cifras de XP a LTX.
- **F5 — Chips de arma** (máx. 10/arma, sustituyen árboles vanilla).
- **F6 — Spawner** de población continua por facción/nivel.
- **F7 — Mundo**: minijefes que desbloquean zonas + puntos de comercio.
- **F8 — Endgame**: horda de Chernóbil y jefe final (~20 headshots, editable).
- **F9 — Pulido**: balance, UI final, empaquetado addon.

### Cambios propuestos respecto al diseño
- Ninguno estructural. Dos ajustes menores surgidos al implementar:
  1. La casilla de roguelike desmarca azazel/warfare/hardcore (incompatibles
     con el modo por su filosofía de guardado), pero **permite** story/routes.
  2. El anuncio de subida de nivel usa `actor_menu.set_msg` (el estándar que
     usan los modos vanilla) en vez de `give_game_news`.
