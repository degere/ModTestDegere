import re

# Reescribe el bloque F5 de items_roguelike_chips.ltx con el template
# COMPLETO de upgrade vanilla (empty_upgrade.ltx): scheme_index,
# precondition/effect/prereq functors. Sin eso el parser del engine
# puede fallar al inicializar las upgrades al arrancar el juego.

TYPES = {
    "dmg": ("prop_damage", "Daño", 0),
    "rof": ("prop_rpm", "Cadencia", 1),
    "acc": ("prop_dispersion", "Precisión", 2),
    "ctrl": ("prop_inertion", "Ergonomía", 3),
    "mag": ("prop_ammo_size", "Cargador", 4),
    "fia": ("prop_reliability", "Fiabilidad", 5),
    "dur": ("prop_durability", "Durabilidad", 6),
}
TIERS = [1, 2, 3, 4, 5]
COSTS = {1: 2500, 2: 6000, 3: 12000, 4: 24000, 5: 50000}

def chip_sec(typ, tier):
    return "roguelike_chip_%s" % typ if tier == 1 else "roguelike_chip_%s_t%d" % (typ, tier)

def effect_lines(typ, tier):
    t = tier
    if typ == "dmg":
        return "hit_impulse = +%d\nbullet_speed = +%d" % (20 * t, 5 * t)
    if typ == "rof":
        return "rpm = +%d" % (30 * t)
    if typ == "acc":
        return "fire_dispersion_base = -%.2f\ncam_dispersion = -%.3f" % (0.01 * t, 0.005 * t)
    if typ == "ctrl":
        return "PDM_disp_base = -%.2f\nPDM_disp_crouch = -%.2f" % (0.02 * t, 0.01 * t)
    if typ == "mag":
        return "ammo_mag_size = +%d" % t
    if typ == "fia":
        return "misfire_probability = -%.2f" % (0.02 * t)
    if typ == "dur":
        return "inv_weight = +0.01"
    return ""

p = 'gamedata/configs/items/items/items_roguelike_chips.ltx'
src = open(p, encoding='utf-8').read()
marker = "\n;;--=========================================================\n;;-- F5: TIERS DE CHIPS"
idx = src.find(marker)
assert idx > 0, "marcador F5 no encontrado"
src = src[:idx]  # truncar bloque F5 previo

out = []
out.append(marker + " (T2-T5) y UPGRADES ASOCIADOS\n")
out.append(";;-- T1 = secciones base. Cada chip es una upgrade del engine\n")
out.append(";;-- con template COMPLETO de empty_upgrade.ltx vanilla.\n")
out.append(";;--=========================================================\n")

for typ, (prop, es, cell) in TYPES.items():
    for tier in TIERS:
        if tier == 1:
            continue
        sec = chip_sec(typ, tier)
        out.append(";;-- Chip de %s T%d\n" % (es, tier))
        out.append("[%s]:roguelike_chip_base\n" % sec)
        out.append("inv_name                                             = %s\n" % sec)
        out.append("inv_name_short                                       = %s\n" % sec)
        out.append("description                                          = %s_description\n" % sec)
        out.append("cost                                                 = %d\n" % COSTS[tier])
        out.append("inv_grid_x                                           = %d\n" % cell)
        out.append("inv_grid_y                                           = 0\n\n")

    for tier in TIERS:
        up = "roguelike_up_%s_t%d" % (typ, tier)
        sect = "roguelike_up_sect_%s_t%d" % (typ, tier)
        chip = chip_sec(typ, tier)
        out.append(";;-- Upgrade del chip %s T%d (template vanilla completo)\n" % (es, tier))
        out.append("[%s]\n" % up)
        out.append("scheme_index            = 0, 0\n")
        out.append("known                   = 1\n")
        out.append("effects                 =\n")
        out.append("section                 = %s\n" % sect)
        out.append("property                = %s\n" % prop)
        out.append("precondition_functor    = inventory_upgrades.precondition_functor_a\n")
        out.append("precondition_parameter  = true\n")
        out.append("effect_functor          = inventory_upgrades.effect_functor_a\n")
        out.append("effect_parameter        = something_here\n")
        out.append("prereq_functor          = inventory_upgrades.prereq_functor_a\n")
        out.append("prereq_tooltip_functor  = inventory_upgrades.prereq_tooltip_functor_a\n")
        out.append("prereq_params           = \n")
        out.append("name                    = %s\n" % chip)
        out.append("description             = %s_description\n" % chip)
        out.append("icon                    = ui_inGame2_upgrade_unavailable\n\n")
        out.append("[%s]\n" % sect)
        out.append("cost = 0\n")
        out.append("value = \"\"\n")
        out.append(effect_lines(typ, tier) + "\n\n")

open(p, 'w', encoding='utf-8', newline='\r\n').write(src + "".join(out))
print("LTX F5 regenerado con template vanilla completo")
