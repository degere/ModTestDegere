# FASE 4 — Perks y resistencias (ABIERTA A EXPANSIÓN)

## Diseño aprobado por el jugador

Dos árboles de perks, ambos visibles en la **nueva pestaña PDA "Perks"**:

1. **Árbol común de RUN** (dentro de la partida): se compra con los puntos
   de nivel (3 puntos por nivel ganado desde el balance final). Se guardan en el
   guardado (m_data) y **se pierden al morir**.
2. **Árboles de CLASE** (metagame, uno por clase: pistol/shotgun/rifle):
   se compran con puntos de **metagame = 5 puntos por nivel de metagame**
   (nivelDerived de la XP total acumulada entre runs). Se guardan en
   `appdata\roguelike_meta.ltx` y **persisten entre runs y partidas**:
   son mejora base permanente de esa clase.

Verificado por el jugador: comprar un perk de clase a mitad de partida y
morir → la siguiente run de esa clase lo tiene de base.

## UI

- Pestaña PDA "Perks" (8º botón; los 7 vanilla se compactaron a ancho 68).
- Layout: **descripción a la izquierda**, **dos listas separadas a la
  derecha** (run arriba, clase abajo con caption de la clase).
- Diseño replicado de las pestañas vanilla (frames, caption, framelines).
- Interacción: clic = ver descripción; clic de nuevo en el mismo = comprar.
- Strings eng/spa completos (nombres, descripciones, captions).

## Perks y cifras (editable en `configs/mods/roguelike_perks.ltx`)

Run (común): run_rad, run_psi, run_burn, run_expl, run_carry, run_wound,
run_maintain y los perks de combate/movimiento. Clase: 7 perks de pistola,
8 de escopeta y 8 de rifle. Además de las resistencias originales, los árboles
incluyen daño, precisión, cadencia, cargador, control, fiabilidad, movilidad y
velocidad de bala según la especialidad. Los perks Weapon* de clase solo se
aplican a las armas de su tipo; los perks comunes de run siguen afectando a
todas las armas.

## Efectos (verificado contra código del engine OpenXRay)

- Resistencias/regeneración: `CActorCondition:Boost*Immunity/Restore`
  (suman y persisten; el vanilla los revierte con valor negativo).
- **Los boosts NO se serializan en los guardados** (ActorCondition::save)
  → se reaplican TODOS en cada spawn del actor (`actor_on_first_update`),
  con guard anti-doble-aplicación por id de actor.
- **Peso**: `BoostMaxWeight` se ejecutaba sin error pero no modificaba los
  valores legibles → se usan los setters directos
  `get/set_actor_max_weight` y `get/set_actor_max_walk_weight`.
- **Desgaste de arma** (`run_maintain`): el engine no permite frenar el
  desgaste → regeneración lenta de condición del arma equipada
  (`condition()` es 0..1 y `SetCondition` fija valor absoluto: seguro).
- **Estadísticas de arma**: el engine parcheado expone `add_hit_power`,
  `get/set_weapon_dispersion`, `add_weapon_recoil`, `set_weapon_rpm`,
  `set_weapon_misfire` (start/end), `add_weapon_mag_size` y
  `get/set_weapon_bullet_speed`. Los perks aplican deltas para no pisar los
  chips ni otros perks; la precisión y los atascos usan los APIs absolutos
  reales de Anomaly. El control de retroceso usa grados en el LTX y se
  convierte a radians en Lua; `roguelike_core.add_weapon_recoil_safe` usa
  `cast_Weapon()` y los setters absolutos de CWeapon para limitar la
  dispersión a valores no negativos, también al cargar guardados.

## Bugs encontrados y corregidos en F4

- Boosts invocados con indexado dinámico `cond["Boost"..effect]` → no
  funcionaban con el binding; dispatch explícito con llamadas directas.
- Nodo XML `roguelike_xp` duplicado en ui_inventory.xml.
- Marcadores de botín dibujándose sobre inventario/PDA/mapa.
- Actor se daba XP a sí mismo al morir (return dentro de pcall).
- XML del highlight sin declaración `<?xml?>` + crashes por instalar con
  el juego abierto (VFS se construye al arrancar: SIEMPRE cerrar el juego
  antes de instalar).

## Estado

**Verificado por el jugador en juego**: pestaña PDA, compra de perks,
peso, resistencias y persistencia entre runs.

**F4 ampliada**: los árboles de clase ya incluyen perks de combate específicos
por arma. Para añadir otro perk, agregar la sección en roguelike_perks.ltx +
entrada en PERKS (en roguelike_perks.script) + strings eng/spa. Los efectos
disponibles son los Boost* de CActorCondition, setters directos de peso/condición
y las APIs nativas de estadísticas de arma verificadas arriba.

## Ampliaciones posterior a la versión inicial (24-dic, release)

- **Perks v2** (`roguelike_perks.script` reescrito): costos por rango, fórmulas
  desde la base, inmunidades agregadas con tope 60% y perk combinada `MaxVital`
  (vida máxima + stamina máxima). Nuevos perks run: `run_scav`, `run_trade`,
  `run_vital`, `run_last`, `run_leech`, `run_adren`; clase: `cls_s_breach`,
  `cls_r_hunter`. Saves legacy (`cost_version = 0`) conservan costo 1 por rango.
- **Ampliación de clases** (+18 perks): pistola +5, escopeta +5, rifle +8;
  efectos `Leech`/`Adren` generalizados con `effect_power_on_kill`.
- **Inmunidades completas**: `WoundImmunity` = balas ("Resistencia balística"),
  `StrikeImmunity` (golpes), `FireWoundImmunity` (incendiarias) y
  `ChemicalBurnImmunity` (químicos), en run y las 3 clases.
- **Chips F4.4 v2 (sin rotura)**: todos los chips excepto `mag` y `wpnheal`
  tienen penalty por tipo, escalando 10% por tier (T1=10% ... T5=50%, tope 90%).
  `effective_totals`/`reapply_item_chips` recalculan stats desde la base y las
  barras/texto muestran valores netos. Canceladas a pedido del jugador: rotura
  de chips, alijo entre runs (F4.5) y muerte no Ironman (F4.7).
- **F4.6 Reputación de facciones** (`roguelike_reputation.script`): dolg y
  freedom; matar miembro -2, matar bandit/monolith/greh +1 a ambas; tramos
  hostil <= -3 / aliado >= 3 con relaciones del engine; comercio y botín
  modificados; misiones PDA por facción.
- **Resumen al morir**: anuncio con zona, bajas, causa de muerte, semilla y XP
  ganada (el flujo activo es el Game Over vanilla).
- **UI PDA**: selección de filas corregida (off-by-one) y rediseño estilo
  Skill System con texturas de la comunidad (ver créditos en README/INSTALACION).

## Balance final de perks (25-dic)

- Run: 3 puntos por nivel; arbol run completo = 143 puntos (max 147 al nivel 50).
- Clase: 5 puntos por nivel de metagame; totales pistol 193, shotgun 207 y
  rifle 198 (max 245 al meta 50). Todos los arboles son completables.
- Costo por rango con multiplicadores: run x1.25, pistol x1.5, shotgun x1.5,
  rifle x1.3, con redondeo a entero (minimo 1). Saves legacy cost_version 0
  conservan costo 1 por rango.
- El engine ya incluye SetMaxHealth/GetMaxHealth y SetMaxPower: la perk
  combinada MaxVital funciona sin parche adicional pendiente.
