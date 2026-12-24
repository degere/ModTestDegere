# Informe del sistema de perks — Mod Roguelike (S.T.A.L.K.E.R. Anomaly 1.5.3 + Modded Exes)

Documento para planificar con otra IA la edición, rebalanceo y ampliación de las perks.
Generado a partir del código real del mod (no es una propuesta, es el estado actual).

## 1. Contexto y archivos

- Motor: Modded Exes (`themrdemonized/xray-monolith`), rama `roguelike-main`.
- Plataforma: S.T.A.L.K.E.R. Anomaly 1.5.3.
- Lógica de perks: `gamedata/scripts/roguelike_perks.script`.
- Valores tuneables: `gamedata/configs/mods/roguelike_perks.ltx` (el script lee `value` y `max` de ahí y los usa en runtime).
- Textos (nombre + descripción por perk): `gamedata/configs/text/spa/string_roguelike.xml` y `.../eng/string_roguelike.xml` (ids `roguelike_perk_<id>` y `roguelike_perk_<id>_desc`).
- UI del PDA: `gamedata/configs/ui/ui_roguelike_perks.xml` + `gamedata/scripts/ui_roguelike_perks_tab.script` (filas con ícono, barra de afiliidad y %, panel de detalle).
- Íconos: textura `ui_icons_ut_traits.dds` / `ui_icons_skills.dds` / `ui_icons_ut_skills.dds`, mapeo por efecto en `ICON_BY_EFFECT` del script de la UI.

## 2. Estado actual: 39 perks

Dos árboles: **run** (común, se compra con puntos de nivel dentro de la partida) y **class** (metagame por clase pistol/shotgun/rifle, se compra con puntos de metagame y persiste entre runs).

| ID | Árbol | Clase | Nombre (SPA) | Efecto | Valor/nivel | Máx. nivel | Rama |
|---|---|---|---|---|---|---|---|
| `run_rad` | run | - | Resistencia a radiaciones | `RadiationImmunity` | 0.08 | 5 | survival |
| `run_psi` | run | - | Resistencia psiquica | `TelepaticImmunity` | 0.08 | 5 | survival |
| `run_burn` | run | - | Resistencia a quemaduras | `BurnImmunity` | 0.08 | 3 | survival |
| `run_expl` | run | - | Resistencia a explosiones | `ExplImmunity` | 0.08 | 3 | survival |
| `run_carry` | run | - | Mula de carga | `MaxWeight` | 10 | 5 | survival |
| `run_wound` | run | - | Piel gruesa | `WoundImmunity` | 0.08 | 3 | survival |
| `run_maintain` | run | - | Mantenimiento (arma) | `WearRegen` | 0.002 | 3 | survival |
| `run_damage` | run | - | Daño de arma | `WeaponDamage` | 0.10 | 3 | combat |
| `run_acc` | run | - | Precisión de arma | `WeaponAcc` | -0.20 | 3 | combat |
| `run_ctrl` | run | - | Control de arma | `WeaponCtrl` | -0.02 | 3 | combat |
| `run_rof` | run | - | Cadencia de tiro | `WeaponRof` | 0.08 | 3 | combat |
| `run_fia` | run | - | Fiabilidad de arma | `WeaponFia` | 0.20 | 3 | combat |
| `run_mag` | run | - | Cargador extenso | `WeaponMag` | 2 | 3 | combat |
| `run_speed` | run | - | Carrera | `MoveRun` | 0.10 | 3 | combat |
| `run_sprint` | run | - | Sprint | `MoveSprint` | 0.10 | 3 | combat |
| `run_jump` | run | - | Salto | `MoveJump` | 0.15 | 3 | combat |
| `cls_p_stamina` | class | pistol | Recuperacion rapida (Pistola) | `PowerRestore` | 0.15 | 3 | combat |
| `cls_p_carry` | class | pistol | Carga ligera (Pistola) | `MaxWeight` | 10 | 3 | survival |
| `cls_p_rad` | class | pistol | Nacido en la Zona (Pistola) | `RadiationImmunity` | 0.08 | 3 | survival |
| `cls_p_damage` | class | pistol | Puntas huecas (Pistola) | `WeaponDamage` | 0.08 | 3 | combat |
| `cls_p_acc` | class | pistol | Puntería rápida (Pistola) | `WeaponAcc` | -0.15 | 3 | combat |
| `cls_p_rof` | class | pistol | Dedo rápido (Pistola) | `WeaponRof` | 0.06 | 3 | combat |
| `cls_p_mag` | class | pistol | Cargador extendido (Pistola) | `WeaponMag` | 1 | 2 | combat |
| `cls_s_wound` | class | shotgun | Endurecido en batalla (Escopeta) | `WoundImmunity` | 0.10 | 3 | survival |
| `cls_s_hp` | class | shotgun | Botiquin de campo (Escopeta) | `HpRestore` | 0.15 | 3 | survival |
| `cls_s_burn` | class | shotgun | A prueba de fuego (Escopeta) | `BurnImmunity` | 0.10 | 3 | survival |
| `cls_s_damage` | class | shotgun | Cartuchos demoledores (Escopeta) | `WeaponDamage` | 0.12 | 3 | combat |
| `cls_s_mag` | class | shotgun | Cargador ampliado (Escopeta) | `WeaponMag` | 1 | 2 | combat |
| `cls_s_ctrl` | class | shotgun | Control de retroceso (Escopeta) | `WeaponCtrl` | -0.03 | 3 | combat |
| `cls_s_fia` | class | shotgun | Mecanismo fiable (Escopeta) | `WeaponFia` | 0.20 | 2 | combat |
| `cls_s_speed` | class | shotgun | Combate cercano (Escopeta) | `MoveRun` | 0.05 | 2 | combat |
| `cls_r_psi` | class | rifle | Escudo psi (Rifle) | `TelepaticImmunity` | 0.10 | 3 | survival |
| `cls_r_expl` | class | rifle | Placa anti-blast (Rifle) | `ExplImmunity` | 0.10 | 3 | survival |
| `cls_r_shock` | class | rifle | Puesta a tierra (Rifle) | `ShockImmunity` | 0.10 | 3 | survival |
| `cls_r_damage` | class | rifle | Penetración (Rifle) | `WeaponDamage` | 0.10 | 3 | combat |
| `cls_r_acc` | class | rifle | Tiro preciso (Rifle) | `WeaponAcc` | -0.20 | 3 | combat |
| `cls_r_ctrl` | class | rifle | Estabilizador (Rifle) | `WeaponCtrl` | -0.025 | 3 | combat |
| `cls_r_fia` | class | rifle | Munición fiable (Rifle) | `WeaponFia` | 0.15 | 2 | combat |
| `cls_r_velocity` | class | rifle | Balas de alta velocidad (Rifle) | `WeaponBulletSpeed` | 0.10 | 3 | combat |

## 3. Cómo se aplican los efectos (técnico)

- **Boost* de CActorCondition** (`BoostRadiationImmunity`, `BoostTelepaticImmunity`, `BoostBurnImmunity`, `BoostExplImmunity`, `BoostWoundImmunity`, `BoostShockImmunity`, `BoostHpRestore`, `BoostPowerRestore`): los boosts NO se serializan en los guardados; se reaplican todos en cada spawn del actor (`apply_all`) y al comprar se aplica solo el delta. El dispatch es explícito (`call_boost`) porque el indexado dinámico no funciona con el binding del engine.
- **MaxWeight**: `BoostMaxWeight` del engine NO surte efecto visible (verificado en juego). Se usan setters directos: `set_actor_max_weight` / `set_actor_max_walk_weight` sumando el valor. **Este es el único perk cuyo efecto el usuario percibe claramente en juego.**
- **MoveRun / MoveSprint / MoveJump**: setters del actor (`set_actor_run_coef`, `set_actor_sprint_koef`, `set_actor_jump_speed`) sumando el delta.
- **Efectos de arma** (`WeaponDamage`, `WeaponAcc`, `WeaponCtrl`, `WeaponRof`, `WeaponFia`, `WeaponMag`, `WeaponBulletSpeed`): API nativa de stats de arma. Cada arma guarda un snapshot de valores base; se sincroniza cada 1 s (`sync_weapon_perks`) y al comprar. Los perks de clase solo afectan armas de su especialidad.
- **WearRegen** (`run_maintain`): el engine no permite frenar el desgaste; se regenera condición del arma equipada en `on_frame_update` (value = condición por segundo por nivel).

## 4. Puntos, afiliidad y persistencia

- Puntos de run: 1 por nivel ganado menos los gastados en perks de run.
- Puntos de clase: (nivel de metagame - 1) menos los gastados; metagame persiste en `appdata/roguelike_meta.ltx`.
- Ramas (F4.3): cada perk tiene rama `combat` o `survival`. Para subir de nivel >1 se exige afiliidad de la rama: requisito = (nivel objetivo - 1) * 5; el nivel 1 es libre. Se gana afiliidad de combate con bajas (bonus por distancia/escopeta) y de supervivencia 1 punto por minuto de run.
- Persistencia: niveles de run en el save de la partida (`roguelike_run`); niveles de clase en `roguelike_meta`. `set_run_levels` filtra ids desconocidos, así que **los IDs de perks deben ser estables** para no romper saves.

## 5. Diagnóstico actual (logs y feedback del usuario)

- En `appdata/logs/xray_gambo.log` se ve `cargado (39 perks)` y efectos aplicados sin errores (p. ej. `efecto TelepaticImmunity x3 aplicado`, `perk de arma cls_r_damage -> nivel 3 en wpn_ak74`). **No hay `FALLO aplicando`**: los efectos existen y se ejecutan.
- Feedback del usuario: muchas perks se sienten obsoletas/inútiles; **solo el de peso (MaxWeight) se percibe útil**.
- Causa probable: valores demasiado chicos para notarse en partida — inmunidades 8–10% por nivel, retroceso de arma 0.02–0.03° por nivel, mantenimiento 0.002 de condición/s. El peso suma +10 kg directos, por eso sí se nota.

## 6. Limitaciones del engine aprendidas (importante para no repetir errores)

- Nunca guardar referencias a objetos de juego; usar IDs + `level.object_by_id`.
- `pcall` no captura crashes C++.
- No iterar `alife():objects()` después de liberar.
- Los boosts de `CActorCondition` y los stats de arma modificados en runtime NO persisten en saves: hay que reaplicarlos en spawn/carga.
- `BoostMaxWeight` no funciona; usar setters directos de peso.
- La API de retroceso espera radians; el LTX usa grados (conversión `* pi/180` en el código).

## 7. Pedido a la otra IA

Proponer un plan para **editar (rebalancear) y añadir perks** para que dejen de sentirse obsoletas. Restricciones:

1. Mantener IDs estables de las perks existentes (compatibilidad con saves) o proveer migración.
2. Si se cambian valores, actualizar `roguelike_perks.ltx` Y los defaults del script Y las descripciones SPA/ENG.
3. Si se agregan perks nuevas: definir id, árbol (run/clase), efecto implementable con la API disponible (ver sección 3 y 6), value, max, rama, nombre+descripción SPA/ENG e ícono.
4. Considerar el sistema de afiliidad por rama al balancear niveles altos.
5. El usuario valora especialmente los efectos de **utilidad/carga (peso)**; las inmunidades y stats pequeños no se perciben.

Preguntas abiertas para el plan:

- ¿Subir valores de los efectos existentes o reemplazar efectos por otros más perceptibles?
- ¿Qué perks nuevas agregar (p. ej. más carga, vida, energía, armadura, sigilo)? ¿Cuáles son implementables con la API del engine?
- ¿Rebalancear también los árboles de clase (metagame) o solo el árbol run?
