# Referencias de balance y fuentes consultadas

Este documento registra las referencias usadas durante el balance del mod. **No
implica que se haya copiado código de esos juegos**: solo se tomaron patrones
generales de progresión y se adaptaron a Anomaly.

## Fuentes consultadas

### Vampire Survivors

- [Enemies — wiki oficial](https://vampire.survivors.wiki/w/Enemies)
  - Oleadas por tiempo, tipos de enemigos elegibles, población mínima e
    intervalo de spawn.
  - Topes de enemigos vivos como protección de rendimiento.
- [Stages — wiki oficial](https://vampire.survivors.wiki/w/Stages)
  - Listas de oleadas predeterminadas por etapa y spawn alrededor del jugador.
- [Level up — wiki oficial](https://vampire.survivors.wiki/w/Level_up)
  - XP dentro de una run con crecimiento casi lineal por tramos.
  - Al subir de nivel se pausa la acción y se eligen mejoras.
- [Experience Gem — wiki oficial](https://vampire.survivors.wiki/w/Experience_Gem)
  - Gemas de XP, radio de imán y multiplicador Growth.
- [Growth — wiki oficial](https://vampire.survivors.wiki/w/Growth)
  - Referencia para entender el multiplicador de XP; no se implementó este stat.
- [Unlocks/Achievements — wiki oficial](https://vampire.survivors.wiki/w/Unlocks)
  - La progresión meta de VS se basa en desbloqueos, no en una curva de XP
    equivalente a la del mod.
- [Enemy system — DeepWiki del remake open-source](https://deepwiki.com/ukagaka/vampire-survivors-test/2.2-enemy-system)
  - Referencia de estructura de un remake en Godot. Las fórmulas exactas de ese
    remake **no se usaron como hechos del juego original**.

### Left 4 Dead

- [The Director — Left 4 Dead Wiki](https://left4deadwiki.com/wiki/The_Director)
- [11 Secrets about LEFT 4 DEAD's AI Director — AiGameDev PDF](https://www.cs.drexel.edu/~so367/teaching/2012/CS680/papers/11%20Secrets%20about%20LEFT%204%20DEAD%e2%80%99s%20AI%20Director%20and%20its%20Procedural%20Zombie%20Population%20%7C%20AiGameDev.com.pdf)

Se consultó como referencia de un sistema adaptativo. **No se implementó un
Director similar** porque el mod usa una tabla predecible por nivel.

## Qué se aplicó realmente al mod

### Oleadas por nivel

La tabla `LEVEL_WAVES` de `gamedata/scripts/roguelike_spawner.script` asigna a
cada nivel de la run:

- facciones ponderadas mediante repeticiones en la lista de squads;
- entre 3 y 5 grupos por evento;
- intervalo real de 240, 220, 200 o 180 segundos según el tramo;
- un tope de seguridad de 80 NPC tracked para evitar problemas de rendimiento.

El nivel 10 prioriza `rl_wave_bandit`, con 5–7 NPC por grupo y variantes
veterano/élite. Los niveles superiores aumentan grupos y facciones más duras.
Las oleadas pueden solaparse; el tope puede retrasar un spawn hasta que baje la
cantidad tracked. El siguiente spawn automático depende únicamente del intervalo
de la tabla de nivel.

### XP y niveles

La curva de run está en `gamedata/scripts/roguelike_progression.script`:

```text
nivel < 20:  20 * nivel
20–39:      400 + 26 * (nivel - 20)
40+:        920 + 32 * (nivel - 40)
```

Los requisitos están duplicados (x2) a petición del jugador. Ejemplos: nivel 1 →
20 XP, nivel 10 → 200 XP, nivel 20 → 400 XP y nivel 49 → 1.208 XP para llegar
al tope 50. Las recompensas por eliminar enemigos no cambiaron.

La curva del metagame está en `gamedata/scripts/roguelike_meta.script`:

```text
XP necesaria = 50 * meta_nivel
```

Con 50.000 XP totales, el metagame queda aproximadamente en el nivel 45, con
500/2250 XP para el siguiente. Las saves existentes se conservan y el metagame
se recalcula con esta curva.

### Chips y enemigos élite

El daño de los chips usa porcentajes lineales sobre la base del arma:

- T1 = 11.25%
- T2 = 22.5%
- T3 = 45%
- T4 = 90%
- T5 = 180%

Los tiers distintos se suman linealmente: T5 + T4 = 270%. No se permite repetir
el mismo tipo y tier en la misma arma. También se añadió
`rl_enemy_bandit_elite` para las oleadas de nivel 10+.

## Qué no se implementó

- No se agregaron gemas de XP, imán, Growth ni el tope de gemas de VS.
- No se copió la fórmula exacta de XP de VS ni la de su remake.
- No se implementó el Director adaptativo de Left 4 Dead.
- El metagame del mod sigue siendo XP propia; no se confundió con los
  desbloqueos de VS.

## Archivos relacionados

- `gamedata/scripts/roguelike_spawner.script`
- `gamedata/scripts/roguelike_progression.script`
- `gamedata/scripts/roguelike_meta.script`
- `gamedata/scripts/roguelike_chips.script`
- `gamedata/configs/misc/squad_descr/squad_descr_roguelike.ltx`
- `gamedata/configs/creatures/roguelike_enemies.ltx`
- `gamedata/configs/mods/roguelike_spawner.ltx`
