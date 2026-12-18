# FASE 3 — Progreso: Loot

**Fecha:** 2026-02 · **Estado:** implementada, PENDIENTE DE PRUEBA EN JUEGO
**Fase anterior:** F2 (metagame) — ✅ verificada en juego

---

## ✅ Lo que se avanzó en esta fase

### 1. `roguelike_loot.script` (NUEVO)
- Al morir un NPC (mismo callback `npc_on_death_callback`), tirada de drop:
  **55% base + 0.5% por nivel de run** del actor (nivel 1 ≈ 55%, nivel 20 ≈ 65%).
- A partir de **nivel 10**: 15% de que toque un **segundo drop**.
- Tablas ponderadas por facción:
  - **Ratas/bajos** (bandit, renegade, zombied): 9x18, postas 12x70, vodka,
    cigarrillos, vendas, lata energética, RGD-5.
  - **Medios** (stalker, csky, freedom): 9x19/5.45/5.56, zhekan, botiquín,
    estimulante, coagulante, antirrad, F1.
  - **Pesados** (dolg, army, killer, isg, greh): 5.56 AP/7.62x39/7.62x51/9x39,
    botiquín militar, estimulante militar, F1, psicobloqueo.
  - **Élite** (monolith): 7.62x54, 9x39, .45 ACP, botiquín/estimulante
    científico, antirrad, F1, psicobloqueo.
- **Partes de mutante** por clsid (secciones verificadas contra el vanilla
  1.5.3): cola de perro + corazón/hígado, ojo de carne, pata/colmillo de
  jabalí, cola/colmillo de pseudoperro, pata/máscara de snork, mano/cerebro
  de burer, mano/cristal de controlador, mandíbula/corazón de sanguífago,
  mano de fracturado, garra/corazón de quimera, ojo/mano de pseudogigante.

### 2. Dónde cae el botín
- **Stalkers**: el item se crea DENTRO del cadáver (`parent = victim`) —
  aparece al registrar el cuerpo junto a su botín vanilla.
- **Mutantes**: sin inventario → caen al suelo (`parent = 65535`).

### 3. Blindaje anti-crash
- Toda sección se valida con `ini_sys:section_exist` antes de crear
  (inventado tras descubrir que los nombres reales usan prefijo
  `mutant_part_`, distinto de la memoria genérica de CoP).
- Toda la cadena en pcall; fallos loggeados con prefijo `[roguelike] loot:`.

### 4. Configuración (`roguelike_mod.ltx`, sección `[loot]`)
- `enabled`, `base_chance`, `level_bonus`, `high_level`, `high_chance` —
  ajustables sin recompilar; se leen defensivamente con defaults.

---

## 🎮 Cómo probarlo

1. Cerrar Anomaly del todo, abrir, partida roguelike (o cargar la actual).
2. Matar 4-5 NPCs (F8 sirve): ~la mitad debería soltar algo extra —
   en stalkers al registrar el cuerpo, en mutantes en el suelo.
3. Matar mutantes: partes de mutante (venderse bien a los mercaderes).
4. Verificación por log (salir desde el menú): líneas
   `[roguelike] loot: drop: ... -> cadaver/suelo`.
5. Partida normal sin casilla: sin drops (el módulo queda inerte).

---

## ⚠️ Riesgos y pendientes de balance

- Las cifras (55% base, tablas) son provisionales de F3; el balance fino
  llega en F9 con datos de juego.
- El drop NO quita el botín vanilla: se suma. Si satura la economía,
  bajar `base_chance` en el LTX.
- Las partes de mutante ya existen en el vanilla con valor de venta —
  F7 las conectaría con el comercio de campamentos.

---

## 📋 Lo que falta (siguientes fases)

- **F4 — Perks y resistencias**: gastar puntos, resistencias, huecos de
  artefacto, árboles de perks por clase + cifras de XP/loot a LTX completo.
- **F5 — Chips de arma** (máx. 10/arma).
- **F6 — Spawner** de población continua (mutantes incluidos).
- **F7 — Mundo**: minijefes + comercio en campamentos (aquí brilla el loot).
- **F8 — Endgame**: Chernóbil + jefe final.
- **F9 — Pulido**: balance, UI final, empaquetado.

---

## Anexo post-cierre: chips dropeables (adelanto de F5)

- 5 chips de arma dropeables de stalkers: 6% normal, 15% élite, dentro del
  cadáver. Items nuevos auto-incluidos vía `items_*.ltx` (sin tocar
  system.ltx). Commit edbd080.
- **Diseño cerrado por el jugador (apunta a F5):** cada chip tendrá
  **5 tiers**; craftear = 5 chips de tier N → 1 de tier N+1 (hasta T5, que
  mejora mucho el arma). Detalle completo en DISEÑO_ROGUELIKE.md §6.
  Los drops actuales serán T1; élites/minijefes/comercio darán tiers
  superiores según §6.

---

## Anexo 2: garantías de drop por enemigo (estado actual)

Todo enemigo (stalker o mutante) muerto en modo roguelike suelta SIEMPRE:

1. **1 chip T1** garantizado (6 tipos, dentro del cadáver si es stalker).
2. **Tirada bonus** de chip de tier alta: 5% + 1%/nivel (cap 60%; élites +10%, cap 70%).
   Techo de tier por nivel del jugador: 1-9→T1, 10-19→T2, 20-29→T3, 30-39→T4, 40+→T5 (élites +1).
3. **2-3 balas garantizadas** (commit nuevo): paquete pequeño de munición
   (caja con `a_elapsed` = 2-3 cartuchos) del pool de munición de su facción,
   o genérico (11 tipos: 9x18, 9x19, 5.45, 5.56, 12x70, 12x76, 7.62x39,
   7.62x51, 9x39, 7.62x54, 11.43). 25% de un segundo paquete de otro tipo.
   Mutantes usan el pool genérico.

---

## Anexo 3: identidad visual de los chips + 7.o chip

- Los 7 chips usan un atlas propio `textures/ui/ui_roguelike_chips.dds`
  (disenos SD del jugador, celdas de 50px, colores fijos por tipo:
  dmg rojo, rof naranjo, acc azul, ctrl cafe, mag blanco, fia verde,
  dur negro) via `icons_texture` + `inv_grid` propio.
- Nuevo chip `roguelike_chip_fia` (fiabilidad, verde): anti-atasco,
  efectivo en F5; ya dropea.
- El atlas se regenera desde los PNG originales del jugador con un
  script corto (Pillow -> DDS RGBA sin comprimir).

---

## Anexo 4: marcadores de botín en el suelo (desactivables)

QoL pedido por el jugador: ver de lejos lo que hay en el piso.

- **Qué marca**: todo item de equipamiento en el suelo (armas, munición,
  botín, chips) dentro de un radio, y **cadáveres** de stalkers y
  mutantes (los vivos quedan excluidos).
- **Cómo**: `roguelike_highlight.script` — HUD propio (CUIScriptWnd) que
  cada 150 ms busca con `level.iterate_nearest` (búsqueda espacial del
  engine, barata) y proyecta un punto brillante con `game.world2ui`.
  Misma técnica que addons tipo Enhanced Ground Items, sin dependencias.
- **Toggle**: tecla **K** en juego (aviso via send_tip, strings eng/spa)
  y sección `[highlight]` en `roguelike_mod.ltx`
  (enabled / radius / max_markers / throttle_ms).
- **Textura**: `ui_roguelike_dot.dds` en **DXT5** — las DDS sin comprimir
  no cargan en el HUD (se ve un cuadrado). Compresor BC1/BC3 propio en
  Python, round-trip verificado. Lección: para texturas de UI nueva,
  siempre DXT.
- Commits: 4e865e3 (feature), 589bad3 (DXT5), 1c298c4 (cadáveres).
- Verificado en juego por el jugador: marcadores visibles y toggle OK.
  (La textura del punto: pendiente confirmación visual final tras DXT5.)
