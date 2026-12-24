# Modo Roguelike — Documento de diseño

**Mod:** ModTestDegere · **Plataforma:** S.T.A.L.K.E.R. Anomaly 1.5.3
**Estado del documento:** borrador v1 — pendiente de validación del jugador.

> Referencias y balance aplicado: [REFERENCIAS_BALANCE.md](REFERENCIAS_BALANCE.md).

---

## 1. Visión general

Un **modo de juego roguelike incremental** para Anomaly, seleccionable como un
modo más en la pantalla de nueva partida. El jugador empieza desarmado y con
poco equipo en la aldea de principiantes de **Cordon (`l01_escape`)**. La
campaña avanza linealmente por Basura, Bar, Military, Radar, Pripyat, Stancia y
Chernóbil. Eliminar enemigos da experiencia;
subir de nivel (1–50) da puntos para **resistencias**, **huecos de artefacto**
y **perks** de especialización con armas. Todo enemigo puede soltar **loot**
(partes de armas, armas especiales). Las armas admiten más modificaciones que
en el juego base (cadencia, precisión, daño…), reutilizando texturas e iconos
del juego original.

Cuatro pilares:

1. **Combate con progresión**: XP → nivel → puntos → stats/perks.
2. **Personajes con memoria**: varios personajes, cada uno con su propio árbol
   de perks único que **persiste entre runs** (progresión metagame).
3. **Loot con suerte sembrada**: el PRNG de la run decide qué suelta cada
   enemigo (reproducible, sin depender del reloj).
4. **Armas con más profundidad**: sistema de mejoras ampliado sobre las armas
   base, sin necesidad de assets nuevos.

---

## 2. Selección de modo

- En la pantalla de **nueva partida** de Anomaly aparece una casilla
  **"Modo Roguelike"** junto a los modos existentes.
- La elección se guarda en el estado persistente de la run
  (`m_data.roguelike.mode = "roguelike"`): los saves saben en qué modo están.
- Sin el modo activo, el juego funciona exactamente igual que Anomaly vanilla
  (el mod es inerte).
- Implementación: parche del UI de nueva partida (`ui_new_game`) + registro
  del modo; se valida contra los scripts desempaquetados de Anomaly.

---

## 3. El mundo y los enemigos

### 3.1 Ámbito y campaña hacia Chernóbil

- La run empieza en **Cordon**, en la aldea de principiantes.
- El combate es **continuo por el mapa**: más enemigos apareciendo por la
  Zona, con la mezcla de facciones escalando según el nivel del jugador.
- **Campaña lineal con mini-jefes fronterizos**: cada acceso a una zona nueva
  está custodiado por un **mini-jefe** (un enemigo más fuerte de lo común).
  Derribarlo desbloquea la siguiente frontera. El piloto previo de Pantanos se
  retiró; no se modifica el contenido vanilla de ese mapa.
- El objetivo final es **Chernóbil**, donde espera el final del modo:
  - una **horda grande de enemigos del monolito**;
  - un **jefe final**: un NPC vanilla potenciado al extremo (más vida y
    resistencia; p. ej. ~20 headshots para caer — cifra editable en LTX de
    balance). Usa modelos vanilla, sin assets nuevos.

### 3.2 Facciones y curva de aparición

| Nivel jugador | Mezcla aproximada               | Equipo típico                     |
|---------------|---------------------------------|-----------------------------------|
| 1–10          | Bandidos                        | Pistolas, escopetas podridas, poco |
| 8–25          | Bandidos + zombis               | SMG, escopetas, algunas mejoras   |
| 20–40         | Zombis + avanzadillas monolito  | Rifles de asalto, artefactos      |
| 35–50         | Monolito (élite)                | Equipamiento de élite, loot raro  |

> La tabla actual de facciones, grupos e intervalos por nivel está en
> [REFERENCIAS_BALANCE.md](REFERENCIAS_BALANCE.md) y en `LEVEL_WAVES`.

- El spawner usa **smart terrains existentes** de las zonas de la campaña y
  crea poblaciones por oleadas; la mezcla se calcula con el PRNG de la run.
- Los enemigos usan configs vanilla (sin NPCs nuevos): el mod cambia *quién
  aparece, con qué y con qué loot*, no sus modelos.

### 3.3 Mutantes en la progresión

- **Los mutantes dan XP** como cualquier enemigo (perros y carniciosos pocos
  puntos, pseudogigantes y quimeras muchos) y cuentan para el progreso de
  dificultad.
- La presencia de mutantes **aumenta con el nivel del jugador** (spawner de
  F6): más mutantes en pantalla conforme avanzas.
- Contrapeso: la **letalidad de los mutantes pequeños baja** (perros,
  carniciosos, jabalíes — dañan menos que vanilla); los grandes (pseudogigante,
  quimera, chupasangre) mantienen o suben su peligrosidad.
- Implementación del balance: overrides de configs de monstruos (LTX),
  cifras editables; se hace junto al spawner en F6.

---

## 4. Sistema de loot

- **Todos los enemigos tienen probabilidad de soltar loot** al morir
  (en su cuerpo, como objetos normales del inventario).
- Tablas de loot por facción y por "tier" de nivel del enemigo:

| Tipo de loot                | Fuente principal        | Rareza |
|-----------------------------|-------------------------|--------|
| Munición y consumibles      | todos                   | común  |
| Partes de armas (mejoras)   | bandidos, zombis        | común/rara |
| Armas modificadas           | élites bandidas         | rara   |
| Armas especiales            | monolito                | épica  |
| Artefactos                  | élites y jefes de oleada| épica  |

- El drop lo decide el **PRNG de la run** (semilla reproducible, ya
  implementado en `roguelike_core`): dos runs con la misma semilla y las
  mismas acciones reciben el mismo loot.
- Las probabilidades se definen en LTX editable
  (`configs/mods/roguelike_mod.ltx` o LTX propio de loot), para poder ajustar
  el balance sin tocar código.

---

## 5. Progresión del personaje

### 5.1 Experiencia y niveles

- **Nivel máximo: 50.**
- XP por eliminar enemigos (según facción y tier); posible bonus por
  headshots y por sobrevivir oleadas.
- Curva actual: crecimiento lineal por tramos inspirada en Vampire Survivors;
  los valores implementados y las fuentes están en
  [REFERENCIAS_BALANCE.md](REFERENCIAS_BALANCE.md). El metagame usa `50 × nivel`.
- Al subir de nivel: mensaje en pantalla y **1 punto de mejora**.

### 5.2 Puntos de mejora (1 por nivel)

Cada punto se gasta en una de estas ramas:

| Rama             | Efecto por punto                                   | Máx. |
|------------------|----------------------------------------------------|------|
| **Resistencias** | +X% a una resistencia (bala, rasguño, quemadura, química, electricidad, radiación, psíquica, golpe) | 10 por resistencia |
| **Huecos de artefacto** | +1 hueco de artefacto equipable             | 3 huecos extra |

- *(Propuesta)* Las resistencias se aplican como mitigación de daño real vía
  interceptación del hit sobre el actor; los huecos extra se materializan como
  "artefactos pasivos" que el jugador equipa (mecánica vanilla compatible).

### 5.3 Sistema mixto: puntos de run y árbol metagame

El sistema de perks tiene **dos capas**:

**Capa 1 — puntos de run (dentro de la partida).** Cada nivel otorga 1 punto
que se reparte libremente entre resistencias, huecos de artefacto y perks de
combate. Estos perks se **pierden al morir**: pertenecen a la run.

**Capa 2 — árbol metagame del personaje (entre partidas).** Cada **personaje**
del roster tiene un árbol propio que se alimenta de la **XP total acumulada en
todas sus runs** (incluidas las muertes). Ese árbol desbloquea **perks únicos
permanentes** con los que el personaje empieza cada run nueva. Cada personaje
tiene una especialización distinta, por ejemplo:

| Personaje | Especialización   | Perk único de ejemplo                      |
|-----------|-------------------|--------------------------------------------|
| "El Pistolero" | Pistolas     | Empieza con pistola mejorada y +15% daño   |
| "El Cazador"   | Escopetas    | Empieza con escopeta y dispersión reducida |
| "El Fusilero"  | Rifles       | Empieza con rifle y +precisión             |

- El roster y sus árboles **viven fuera de los guardados** (persisten aunque
  se borre la partida): es la progresión incremental del modo.
- Empezar una run permite elegir personaje del roster; crear personaje nuevo
  es gratis. *(Propuesta)* v1 lanza con 3 personajes (escopeta, pistola,
  rifle) y árboles sencillos — "algo no tan complicado", ampliable después.
- Implementación de la persistencia metagame: fichero de settings en
  `$app_data_root$` (la misma vía que usa MCM para su configuración); se
  valida el mecanismo exacto durante F1.

---

## 6. Sistema de chips de arma

*(Decisión: sustituye a los árboles de mejora vanilla dentro del modo.)*

Las armas del juego base mejoran **chips** en lugar de los árboles de mejora
de Anomaly. Sin assets nuevos: los chips reutilizan iconos y texturas base.

- **Cada arma admite un máximo de 10 chips.**
- Los chips son **objetos del inventario** (looteables, §4, comprables, §6.bis,
  e intercambiables); se instalan sobre el arma desde el inventario.
- Categorías de chip:

| Chip        | Efecto típico                            |
|-------------|------------------------------------------|
| Cadencia    | + cadencia de disparo                    |
| Precisión   | − dispersión, menos retroceso            |
| Daño        | + daño por disparo                       |
| Fiabilidad  | − desgaste por uso, menos atascos        |
| Ergonomía   | − peso, + velocidad de puntería          |
| Cargador    | + capacidad del cargador                 |
| **Durabilidad** | − desgaste del objeto; **ÚNICO chip polivalente: se instala en armas Y en armaduras** (petición del jugador, F5) |

- **TIERS DE CHIP (decisión cerrada, petición del jugador — F5):**
  - Cada categoría de chip tiene **5 tiers** (Tier 1 → Tier 5).
  - **Crafting vertical: 5 chips de una tier se funden en 1 chip de la tier
    superior** (5×T1 → 1×T2; 5×T2 → 1×T3; … hasta T5). El crafting se hace
    desde el inventario/PDA, sin estaciones de trabajo.
  - **Tier 5 es el salto de calidad**: mejora MUY notablemente el arma (la
    diferencia entre un arma con T5 y sin chips debe sentirse al disparar).
  - Coste total de un T5 desde cero: 5^4 = 625 chips T1 (obviamente se
    consiguen por drops de élite/comercio, no solo por fundición — ver abajo).
  - **Drops por tier (F3/F5/F6):** facciones bajas sueltan T1; élites (militares,
    killers, monolito…) sueltan T2 ocasionalmente; minijefes (§3.1) y cofres
    de zona desbloqueada (F7) pueden soltar T3-T4. El comercio (§6.bis) vende
    T2-T3 y, muy caro, T4. T5: solo crafting + evento endgame (F8).
  - **Regla del jugador (cerrada en F3):** TODO enemigo suelta SIEMPRE un
    chip T1 (garantizado). Encima, tirada BONUS de chip de tier alta:
    **5% + 1% por nivel de run** (cap 60%), élites +10% (cap 70%); el tier
    del bonus usa el techo por nivel — nivel 1-9: T1, 10-19: T2, 20-29: T3,
    30-39: T4, 40+: T5 — con +1 de techo para élites. Ejemplo: a nivel 50
    todo enemigo da un T1 fijo y puede soltar hasta un T5 (más aún si es
    élite).
  - Implementación F5: secciones por tier (`roguelike_chip_dmg_t1..t5`), los
    drops actuales de F3 pasan a ser T1, y el crafting usa el sistema de
    recetas del inventario o un mini-UI en el PDA.
- Los chips admiten rangos/calidad (ej. Chip de Daño I / II / III); combinar
  los 10 huecos es la "build" del arma.
- El arma equipada lo indica en su nombre (ej. "AKM [Daño+2] [Precisión+1]")
  y la descripción detalla los efectos.
- Dentro del modo roguelike los árboles de mejora vanilla quedan **fuera de
  juego** (un solo sistema, fácil de balancear).

## 6.bis Comercio: puntos de compra y venta

- **Puntos de comercio en lugares comunes de stalkers** (campamentos,
  refugios, asentamientos vanilla del mapa).
- **Compra**: equipamiento bueno pero **muy caro** (chips de calidad, armas
  especiales, artefactos) — el oro de la run tiene destino.
- **Venta**: se vende todo lo que no se quiera (loot sobrante, armas cogidas
  a los enemigos).
- Los precios escalan con la economía del modo (tablas LTX de balance
  editables); vendedores vanilla reutilizados como puntos de comercio.

## 6.ter Capacidad de carga

- La **capacidad de carga base del actor aumenta** respecto a Anomaly
  (editable en LTX de balance) para acompañar el loot constante y el comercio.
- *(Propuesta)* Además, un punto de mejora opcional de la rama de stats puede
  dar carga extra por punto, con máximo definido.

---

## 7. Muerte y final de run

Al morir el jugador:

1. Sube su **contador de intentos** y registra el progreso metagame.
2. El nivel, la XP de run, los puntos y los perks de run vuelven a sus
   valores iniciales; la semilla, la clase y el metagame se conservan.
3. Se crea un **cadáver/stash persistente en el punto de muerte**. El equipo
   no se borra: se clona en una caja `inv_backpack`, conservando condición,
   munición, addons y chips. Una tarea normal del PDA señala el cadáver y el
   stash no desaparece hasta que el jugador lo vacía.
4. Los mini-jefes y el encuentro final se reinician, y el actor regresa a
   **Cordon (`l01_escape`)** para comenzar otro intento desde el nivel 1.

Este bucle "muero → pierdo la run → recupero mi equipo en el cadáver → empiezo
de nuevo" mantiene el progreso metagame sin perder la recuperación del botín.

---

## 8. Persistencia (esquema)

Estado de la run en `m_data.roguelike` (serializado por Marshal; ya operativo):

```lua
m_data.roguelike = {
    version   = 1,
    seed      = 12345,        -- semilla de la run (PRNG reproducible)
    attempt   = 2,            -- número de intento
    active    = true,
    mode      = "roguelike",  -- modo elegido en nueva partida
    level     = 7,            -- nivel del personaje (1..50)
    xp        = 1340,
    points    = 2,            -- puntos de mejora sin gastar
    resist    = { bullet = 2, burn = 0, ... },
    art_slots = 1,            -- huecos extra de artefacto comprados
    perks     = { pistol = 1, shotgun = 0, ... },
    modifiers = {},           -- modificadores activos de la run
}
```

Los cadáveres se guardan aparte en `m_data.roguelike_corpse`: IDs de las
cajas, orden, nivel y vértices de cada punto de muerte. Los objetos permanecen
como hijos ALife de cada `inv_backpack`; los metadatos de chips se remapean a
los nuevos IDs al clonar.

Además, fuera de los guardados (persistencia metagame entre runs):

```lua
-- fichero de personaje(s) en $app_data_root$ (mecanismo tipo MCM)
roguelike_meta = {
    version     = 1,
    active_char = "pistolero",
    characters  = {
        pistolero = { xp_total = 4500, perks = { pistol_master = 2 }, ... },
        cazador   = { xp_total = 1200, perks = {}, ... },
        fusilero  = { xp_total = 0,    perks = {}, ... },
    },
}
```

Reglas: solo tipos serializables (números, strings, booleanas, tablas);
siempre con valores por defecto al cargar (`or`), para tolerar guardados
antiguos y actualizaciones del mod.

---

## 9. Arquitectura (scripts)

| Script                        | Responsabilidad                                   | Estado |
|-------------------------------|---------------------------------------------------|--------|
| `roguelike_core.script`       | PRNG con semilla, config LTX, logging             | ✅ hecho |
| `roguelike_bootstrap.script`  | Registro de callbacks (patrón on_game_start)      | ✅ hecho |
| `roguelike_run.script`        | Ciclo de run, muerte, persistencia m_data         | ✅ hecho |
| `roguelike_progression.script`| XP, niveles, puntos, resistencias, slots          | planeado |
| `roguelike_meta.script`       | Roster de personajes, XP metagame, árboles        | planeado |
| `roguelike_loot.script`       | Tablas de loot y drops al morir enemigos          | planeado |
| `roguelike_spawner.script`    | Población continua y escalado de facciones        | planeado |
| `roguelike_weapons.script`    | Sistema de chips (máx. 10 por arma) y stats       | planeado |
| `roguelike_perks.script`      | Perks de run y perks únicos metagame              | planeado |
| `roguelike_trade.script`      | Puntos de compra/venta y precios                  | planeado |
| `roguelike_campaign.script`   | Minijefes fronterizos y desbloqueo de zonas       | ✅ hecho |
| `roguelike_world.script`      | Protección del spawn de Cordon y puerta del mercader | ✅ hecho |
| `roguelike_corpse.script`     | Cadáver persistente, clon de inventario y tarea PDA | ✅ implementado; prueba en juego pendiente |
| `roguelike_endgame.script`    | Horda final y jefe de Chernóbil                   | ✅ implementado; prueba en juego pendiente |
| `roguelike_mission.script`    | Misión Roguelike: fronterizos + jefe final        | ✅ implementado; prueba en juego pendiente |
| `configs/misc/task/tm_roguelike.ltx` | Definición de la tarea storyline Roguelike | ✅ implementado; prueba en juego pendiente |
| `roguelike_ui.script`         | Panel de personaje / nivel (y MCM si procede)     | planeado |

Configs nuevos: `configs/roguelike/loot.ltx`, `progression.ltx`,
`weapons_parts.ltx` (todo editable sin recompilar). Textos en
`configs/text/{eng,spa}/string_roguelike.xml`.

---

## 10. Decisiones ya tomadas

1. **Muerte**: roguelite — la run se pierde, pero el personaje gana XP
   metagame y desbloquea perks únicos permanentes (§5.3, §7).
2. **Perks**: sistema mixto — puntos de run para stats/resistencias + árbol
   metagame por personaje alimentado por XP total acumulada (§5.3).
3. **Combate**: población continua por el mapa; campaña hacia Chernóbil con
   horda de monolito y jefe final (§3.1).
4. **Roster v1**: 3 personajes (pistola / escopeta / rifle); ampliable en
   versiones futuras.
5. **Mapa**: abierto, con minijefes custodiando el acceso a cada zona nueva
   (derrota minijefe → desbloquea exploración) (§3.1).
6. **Jefe final**: NPC vanilla potenciado al extremo (~20 headshots; editable
   en LTX) (§3.1).
7. **Armas**: sistema de chips (máx. 10 por arma) que **sustituye** a los
   árboles vanilla dentro del modo (§6).
8. **Comercio**: puntos de compra/venta en lugares comunes de stalkers;
   equipamiento bueno muy caro, se vende el sobrante (§6.bis).
9. **Carga**: capacidad de carga base aumentada (§6.ter).

## 10.bis Decisiones abiertas (afinables durante el desarrollo)

1. **Cifras del jefe y minijefes**: vida/resistencia exactas — editables en
   LTX de balance, se ajustan con playtesting.
2. **Detalle de chips**: rangos de calidad (I/II/III), stacking por categoría,
   precio de cada uno — se define en las tablas LTX de F5.
3. **Ubicaciones exactas de los puntos de comercio** y si el inventario rota.
4. **Minijefes**: ¿cuántos por zona y si reaparecen en nuevas runs.

---

## 11. Roadmap

- **F0 — Esqueleto** *(completado)*: PRNG con semilla, callbacks verificados
  contra la API de Anomaly 1.5.3, persistencia m_data, instalador.
- **F1 — Modo y progresión**: casilla "Modo Roguelike" en nueva partida, XP y
  niveles 1–50, puntos, capacidad de carga base aumentada, panel básico.
- **F2 — Metagame**: roster de personajes, XP total, árbol de perks únicos,
  persistencia entre runs.
- **F3 — Loot**: tablas de loot y drops por muerte de enemigo.
- **F4 — Perks y resistencias**: efectos reales sobre el combate (capa 1).
- **F5 — Armas**: sistema de chips (máx. 10 por arma).
- **F6 — Spawner**: población continua y escalado de facciones.
- **F7 — Mundo**: minijefes que desbloquean zonas y puntos de comercio.
- **F8 — Endgame**: campaña a Chernóbil, horda de monolito y jefe final — implementado en el repo; validación en juego pendiente.
- **F9 — Pulido**: balance, UI final, empaquetado como addon instalable.
