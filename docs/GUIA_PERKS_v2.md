# Guía de perks: Mod Roguelike — v2 (corregida)

Basada en la guía original de Claude · correcciones a pedido de Victor Gamboa · 24 de diciembre de 2026

## Cambios respecto a la versión original

1. **No se toca el hook de muertes**: se mantiene el comportamiento actual (no se agrega filtro por "quien mata"). Las perks de baja funcionan con el evento de muerte actual.
2. **Se elimina `run_metab` (hambre)**: no es necesaria. En su lugar entra `run_vital`.
3. **Vida y stamina van combinadas en una sola perk que sube los MAXIMOS**: un perk sube la **vida máxima Y la stamina máxima a la vez** (no son perks separadas, no es regeneración). Se aplica en el árbol run (`run_vital`) y en los árboles de clase (`cls_p_stamina` y `cls_s_hp` pasan a tener el mismo efecto combinado).
   - **Stamina máxima**: implementable desde Lua (`SetMaxPower` / `GetMaxPower` ya están expuestos en el engine).
   - **Vida máxima**: el engine solo expone `GetMaxHealth` (no hay setter ni binding Lua). **Requiere parchear el engine**: agregar `SetMaxHealth` a `CEntityCondition` y su binding en `ActorCondition_script.cpp`, recompilar Modded Exes (DX11 x64) y reemplazar `AnomalyDX11.exe`. El repo ya tiene el proceso de patch + build.

## Reglas base

- El personaje llega a nivel 50, así que cada run entrega **49 puntos de perks de run**.
- Las perks de clase **no gastan puntos de run**. Usan puntos de metagame, que también llegan hasta nivel 50 (49 puntos) y persisten entre runs.
- Los IDs existentes no cambian.
- Los valores, costos y perks nuevas son propuestas que hay que probar en juego.

## Presupuesto de puntos

Hoy cada rango cuesta 1 punto y el árbol de run tiene 54 rangos. Con 49 puntos se compra el 91 %, así que casi no hay decisiones. Con ocho perks nuevas y costo creciente, el árbol cuesta 101 puntos y cada run alcanza cerca de la mitad.

### Costo en el árbol de run

| Perk de | Costo por rango | Total |
| --- | --- | --- |
| 2 rangos | 1, 1 | 2 |
| 3 rangos | 1, 1, 2 | 4 |
| 5 rangos | 1, 1, 2, 2, 3 | 9 |

### Costo en los árboles de clase

Con 1 punto por rango, pistola se completa con 20 puntos, en el nivel 21 de metagame. Con estos costos hay progreso durante los 50 niveles.

| Perk de | Costo por rango | Total |
| --- | --- | --- |
| 2 rangos | 1, 3 | 4 |
| 3 rangos | 1, 3, 5 | 9 |

| Clase | Costo del árbol | Alcanzable con 49 |
| --- | --- | --- |
| Pistola | 58 | 84 % |
| Escopeta | 61 | 80 % |
| Rifle | 71 | 69 % |

### Afinidad

Se mantiene la regla actual: el rango 1 es libre y cada rango siguiente pide `(rango - 1) * 5` de la afinidad de su rama. El rango 3 pide 10 y el rango 5 pide 20.

## Árbol de run: supervivencia

Cuesta 57 puntos. (`run_metab` fue reemplazada por `run_vital`, mismo costo: 3 rangos = 4 puntos, así que el total no cambia.)

| ID | Perk | Por rango | Rangos | Costo |
| --- | --- | --- | --- | --- |
| `run_carry` | Mula de carga | +10 kg | 5 | 9 |
| `run_rad` | Resistencia a radiación | +0.15 de inmunidad | 5 | 9 |
| `run_psi` | Resistencia psíquica | +0.15 de inmunidad | 5 | 9 |
| `run_burn` | Resistencia a quemaduras | +0.15 | 3 | 4 |
| `run_expl` | Resistencia a explosiones | +0.15 | 3 | 4 |
| `run_wound` | Piel gruesa | +0.15 | 3 | 4 |
| `run_maintain` | Mantenimiento | +0.002 de condición/s | 3 | 4 |
| `run_scav` (nueva) | Carroñero | +10 % de botín extra | 3 | 4 |
| `run_trade` (nueva) | Regateo | 8 % de descuento | 3 | 4 |
| `run_vital` (nueva) | Vitalidad y energía | +vida máxima Y +stamina máxima a la vez (propuesta: +0.05 cada una por rango) | 3 | 4 |
| `run_last` (nueva) | Último recurso | Bajo 25 % de vida, +15 % de velocidad por 5 s; espera de 60 s | 2 | 2 |

## Árbol de run: combate

Cuesta 44 puntos.

| ID | Perk | Por rango | Rangos | Costo |
| --- | --- | --- | --- | --- |
| `run_damage` | Daño de arma | +15 % | 3 | 4 |
| `run_acc` | Precisión | -15 % de dispersión | 3 | 4 |
| `run_ctrl` | Control | -12 % de retroceso | 3 | 4 |
| `run_rof` | Cadencia | +10 % | 3 | 4 |
| `run_fia` | Fiabilidad | -20 % de fallos | 3 | 4 |
| `run_mag` | Cargador extenso | +3 balas | 3 | 4 |
| `run_speed` | Carrera | +0.10 | 3 | 4 |
| `run_sprint` | Sprint | +0.10 | 3 | 4 |
| `run_jump` | Salto | +0.15 | 3 | 4 |
| `run_leech` (nueva) | Segundo aliento | 4 % de vida por baja | 3 | 4 |
| `run_adren` (nueva) | Adrenalina | 10 % de energía por baja | 3 | 4 |

## Tres builds de 49 puntos

Los números entre paréntesis son puntos gastados.

| Build | Compra |
| --- | --- |
| Asalto | Todo combate (44), `run_carry` rango 3 (4) y `run_rad` rango 1 (1) |
| Superviviente | `run_carry`, `run_rad` y `run_psi` al máximo (27); `run_wound`, `run_maintain`, `run_scav`, `run_vital` y `run_trade` al máximo (20); `run_last` (2) |
| Mixta | `run_carry` al máximo (9); daño, precisión, cadencia, cargador, control, `run_leech`, `run_scav` y `run_wound` al máximo (32); `run_rad` rango 3 (4); `run_last` (2); `run_psi` rango 2 (2) |

## Árboles de clase

Las perks de arma solo afectan armas de la especialidad.

### Pistola

| ID | Perk | Por rango | Rangos |
| --- | --- | --- | --- |
| `cls_p_stamina` | Vitalidad y energía | +vida máxima Y +stamina máxima a la vez (propuesta: +0.05 cada una por rango) | 3 |
| `cls_p_carry` | Carga ligera | +10 kg | 3 |
| `cls_p_rad` | Nacido en la Zona | +0.15 contra radiación | 3 |
| `cls_p_damage` | Puntas huecas | +10 % de daño | 3 |
| `cls_p_acc` | Puntería rápida | -10 % de dispersión | 3 |
| `cls_p_rof` | Dedo rápido | +8 % de cadencia | 3 |
| `cls_p_mag` | Cargador extendido | +2 balas | 2 |

### Escopeta

| ID | Perk | Por rango | Rangos |
| --- | --- | --- | --- |
| `cls_s_wound` | Endurecido en batalla | +0.15 contra heridas | 3 |
| `cls_s_hp` | Vitalidad y energía | +vida máxima Y +stamina máxima a la vez (propuesta: +0.05 cada una por rango) | 3 |
| `cls_s_burn` | A prueba de fuego | +0.15 contra fuego | 3 |
| `cls_s_damage` | Cartuchos demoledores | +15 % de daño | 3 |
| `cls_s_ctrl` | Control de retroceso | -12 % de retroceso | 3 |
| `cls_s_mag` | Cargador ampliado | +1 cartucho | 2 |
| `cls_s_fia` | Mecanismo fiable | -20 % de fallos | 2 |
| `cls_s_speed` | Combate cercano | +0.05 de carrera | 2 |
| `cls_s_breach` (nueva) | Asalto | Baja a menos de 10 m: +15 % de velocidad por 4 s | 2 |

### Rifle

| ID | Perk | Por rango | Rangos |
| --- | --- | --- | --- |
| `cls_r_psi` | Escudo psi | +0.15 contra psi | 3 |
| `cls_r_expl` | Placa anti-blast | +0.15 contra explosiones | 3 |
| `cls_r_shock` | Puesta a tierra | +0.15 contra electricidad | 3 |
| `cls_r_damage` | Penetración | +12 % de daño | 3 |
| `cls_r_acc` | Tiro preciso | -15 % de dispersión | 3 |
| `cls_r_ctrl` | Estabilizador | -10 % de retroceso | 3 |
| `cls_r_velocity` | Alta velocidad | +10 % de velocidad de bala | 3 |
| `cls_r_fia` | Munición fiable | -15 % de fallos | 2 |
| `cls_r_hunter` (nueva) | Cazador | Baja a más de 50 m: 15 % de energía | 2 |

## Cómo implementarlo

### 1. Corregir las fórmulas

- **Precisión:** hoy resta 0.20 a un valor en radianes, con piso de 0.01, y puede empeorar un arma precisa. Usa `base * (1 - suma)`, con un máximo de 60 % entre run, clase y chips.
- **Control:** calcula la reducción como porcentaje del retroceso base leído de la configuración del arma.
- **Fiabilidad y cadencia:** calcula desde el valor base, nunca sobre el valor ya modificado.
- **Inmunidades:** fija un tope que incluya el traje, para no volver al jugador inmune.

### 2. Agregar el costo por rango

- Define `cost = 1,1,2,2,3` en `roguelike_perks.ltx`.
- Calcula los puntos gastados sumando el costo de cada rango comprado.
- En saves antiguos el gasto nuevo puede superar lo ganado. Devuelve las perks de run o aplica el costo solo a runs nuevas; haz lo mismo con el metagame.

### 3. Crear las perks nuevas

- Agrega la definición en el script y en el `.ltx`, con su rama.
- Crea `roguelike_perk_<id>` y `roguelike_perk_<id>_desc` en SPA y ENG.
- Reutiliza un ícono existente en `ICON_BY_EFFECT`.
- Las de baja se enganchan al evento de muerte de NPC actual (se mantiene el hook como está; no se agrega filtro por quien mata).
- La perk combinada **Vitalidad y energía** (`run_vital`, `cls_p_stamina`, `cls_s_hp`) sube los MAXIMOS de vida y stamina a la vez con el mismo nivel:
  - Stamina máxima: `conditions():SetMaxPower(conditions():GetMaxPower() + value)` (Lua, sin parche de engine).
  - Vida máxima: requiere el parche de engine (`SetMaxHealth` + binding Lua) y recompilar; luego `conditions():SetMaxHealth(...)`.
  - Al spawnear/cargar el actor hay que reaplicar los máximos sin stacking (mismo patrón del guard `applied_actor` que usan los boosts actuales); los valores base se leen al spawnear.
- Los bonos temporales guardan el valor añadido y lo retiran una sola vez, también al cargar o cambiar de nivel.

## Orden y pruebas

- [ ] Corregir fórmulas y registrar el valor antes y después de cada efecto.
- [ ] Mostrar en la PDA valor actual, siguiente rango y costo.
- [ ] Activar el costo por rango.
- [ ] Ajustar los valores existentes.
- [ ] Agregar las perks nuevas de dos en dos.
- [ ] Probar compra, guardado, carga, cambio de nivel y muerte sin bonos duplicados.
- [ ] Jugar una run con cada build y anotar en qué nivel se consigue cada rango 3 y 5.

## Actualización final implementada (25-dic)

La guía anterior describía el estado inicial (1 punto por nivel y costos base).
El estado actual ya implementado es:

- Run: 3 puntos por nivel; arbol run = 143 puntos.
- Clase: 5 puntos por nivel de metagame; arboles pistol 193, shotgun 207 y
  rifle 198 puntos.
- Multiplicadores de costo por arbol: run x1.25, pistol x1.5, shotgun x1.5,
  rifle x1.3 (redondeo por rango).
- `SetMaxHealth` ya está parcheado, compilado y desplegado en el engine; la
  perk MaxVital (vida maxima + stamina maxima) esta funcionando.
