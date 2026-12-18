# FASE 2 — Progreso: Metagame (roster + persistencia + panel PDA)

**Fecha:** 2026-02 · **Estado:** cHECKMARK COMPLETADA Y VERIFICADA EN JUEGO
**Fase anterior:** F1 (modo y progresión) — ✅ verificada en juego

---

## ✅ Lo que se avanzó en esta fase

### 1. Metagame persistente entre partidas (`roguelike_meta.script`, NUEVO)
- Roster de **3 personajes-clase**: `pistol` / `shotgun` / `rifle`.
- Cada personaje acumula **XP total** que PERSISTE entre runs Y entre
  partidas: NO vive en los guardados, sino en
  **`$app_data_root$roguelike_meta.ltx`** (la carpeta appdata de Anomaly).
  Patrón vanilla copiado del modo ironman: `io.open` +
  `getFS():update_path("$app_data_root$")`.
- Por personaje se guarda: `xp` (total), `runs` (nº de runs empezadas),
  `best_level` (mejor nivel alcanzado en una run).
- Formato de fichero tolerante (clave=valor por sección); si falta el
  fichero o una clave, el estado empieza en 0 sin romper nada.
- **Nivel de metagame** derivado de la XP total: curva `150 · n^1.4`
  (más lenta que la de run, es un proyecto a largo plazo). Provisional F2.
- Guardado: inmediato en eventos raros (inicio/muerte de run), con
  throttle de 5s en cada kill; `save_now()` también en `on_game_end`.

### 2. Elección de clase en la pantalla de nueva partida
- 3 casillas nuevas (excluyentes) junto a "Modo Roguelike":
  **Pistola / Escopeta / Rifle** (`check_roguelike_class_*`), en
  `ui_mm_faction_select.xml` + `_16.xml`.
- `ui_mm_faction_select.script`: init + callbacks + exclusión mutua +
  escritura de `new_game_roguelike_class` en `OnStartGame` (solo con el
  modo activo; sin clase marcada → pistola por defecto).
- `roguelike_run.read_mode()` lee la clase (tipo 3 = string, como
  `new_game_faction` vanilla) y la fija en el estado de run.
  ORDEN CORREGIDO: `read_mode()` ahora corre DESPUÉS de `new_run()`
  (new_run limpia el estado y antes pisaba la clase).

### 3. Conexión progresión → metagame
- Cada kill con XP: `roguelike_meta.add_xp(clase, xp)` (la XP cuenta
  para la run Y para el personaje del roster).
- Inicio de run: `register_run_start(clase)` (runs + 1).
- Muerte del actor: `register_death(clase, nivel)` (best_level).
- Todo con pcall: si el metagame falla, la run sigue funcionando.

### 4. Panel de nivel/XP en el PDA
- **Pestaña CONTACTOS** del PDA (es la que es 100% script-driven; la
  ventana principal la rellena C++ y no es editable): barra superior,
  a la derecha, texto ámbar:
  `Roguelike: Pistola - Nivel 3 (45/82 XP) - Meta 1 - Intento 0`
- `pda_contacts_16.xml` + `ui_pda_contacts_tab.script` (vanilla 1.5.3 +
  parche mínimo): `InitStatic("roguelike_panel")` en pcall, texto
  actualizado en `Reset()` (se llama al abrir la pestaña y con el
  auto-refresco de 5s), oculto si el modo no está activo.
- Textos nuevos eng/spa en `string_roguelike.xml` (clases + formato del
  panel). El formato usa placeholders `$CLASE$/$NIVEL$/...` (con
  `%$...%$` escapados en el gsub — el `$` final es ancla en Lua 5.1).

---

## 🎮 Cómo probarlo

1. **Cerrar Anomaly por completo y volver a abrir** (los cambios no
   aplican con el juego abierto).
2. Nueva partida → deben verse las 3 casillas de clase a la derecha de
   "Modo Roguelike". Marcar modo + clase y empezar.
3. El anuncio "Run iniciada" debe salir igual que en F1.
4. Abrir el PDA → pestaña CONTACTOS → panel arriba a la derecha con
   clase, nivel, XP, meta e intento.
5. Matar 3 bandidos (F8): el panel debe mostrar XP actualizada al
   auto-refrescarse (o al cerrar/abrir el PDA).
6. **PRUEBA CLAVE DE F2**: salir al menú principal, entrar en OTRA
   partida nueva (roguelike) y matar 1 bandido: el metagame de la clase
   debe seguir acumulando. Fichero de referencia:
   `D:\Anomaly-1.5.3-Full.2\appdata\roguelike_meta.ltx` (abrir con bloc
   de notas para ver las cifras crudas).
7. Partida normal (sin casilla): PDA sin panel, todo vanilla.

---

## ⚠️ Riesgos y puntos a validar

- **`$app_data_root$`**: si la instalación de Anomaly lo redirige (es
  configurable en fsgame.ltx), el fichero cae donde apunte el alias —
  es lo correcto, pero localizar el fichero puede variar.
- `io.open` y `getFS()` existen en los scripts vanilla (ironman los
  usa), pero si alguna build del motor los restringiera, el metagame
  degradaría a "solo en memoria" (sin crash — todo en pcall).
- El panel del PDA se actualiza al abrir la pestaña / auto-refresh, no
  en vivo durante el combate.
- Los 3 ficheros vanilla nuevos sobrescritos (`pda_contacts_16.xml`,
  `ui_pda_contacts_tab.script`) pueden chocar con otros addons que toquen
  la pestaña contactos.

---

## 📋 Lo que falta (siguientes fases)

- **F3 — Loot**: tablas y drops por muerte.
- **F4 — Perks y resistencias**: gastar puntos de run, resistencias,
  huecos de artefacto; **árboles de perks únicos por clase** (aquí
  conecta el metagame de F2); cifras de XP a LTX.
- **F5 — Chips de arma** (máx. 10/arma, sustituyen árboles vanilla).
- **F6 — Spawner** de población continua (mutantes incluidos).
- **F7 — Mundo**: minijefes + comercio.
- **F8 — Endgame**: Chernóbil + jefe final.
- **F9 — Pulido**: balance, UI final, empaquetado.

### Cambios propuestos respecto al diseño
- El nivel de metagame se DERIVA de la XP total (no es un contador
  aparte): menos estado, imposible desincronizar.
- La clase vive en el estado de run (m_data), no en el fichero de
  metagame: cada partida sabe qué personaje es; el fichero solo
  acumula totales.
- Ficheros vanilla nuevos sobrescritos: `pda_contacts_16.xml` y
  `ui_pda_contacts_tab.script` (total vanilla sobrescrito: 8 ficheros).

---

## ✅ Verificación en juego (cierre de fase)

- Desplegable "Clase (Roguelike)" en nueva partida: OK (sustituyo a las 3
  casillas; patron vanilla list_timer). Commit 6a2b811.
- Crash 1 (LoadRogueClass nil): cabecera suelta de OnCheckResetList de F1
  anidaba las funciones roguelike. Restaurado cuerpo vanilla. d47fae5.
- Crash 2 (SetText nil en PDA): el texto va sobre TextControl() del static
  (patron vanilla ui_pda_radio_tab). 641271a.
- Panel del PDA: movido a la franja inferior de contactos (y=712). 36732b6.
- Loadout por clase VERIFICADO: escopeta entrega wpn_bm16 = "TOZ-66
  (sawn-off)" + 3 cajas de 12x70 en la mochila (parent_id = actor). El
  82% de condicion es la condicion natural de spawn del arma. cb7c592/36732b6.
- Metagame persistente VERIFICADO: appdata/roguelike_meta.ltx acumulo
  [shotgun] xp=40, runs=3 a lo largo de varias partidas del jugador.
- Nota operativa: cerrar el juego con Alt+F4 / matando el proceso pierde
  el log en buffer; para diagnosticar, salir desde el menu del juego.
