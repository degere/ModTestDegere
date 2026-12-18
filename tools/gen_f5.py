import re

TYPES = {
    "dmg": ("prop_damage",   "Damage",      "Daño",       0),
    "rof": ("prop_rpm",      "Fire rate",   "Cadencia",   1),
    "acc": ("prop_dispersion","Precision",  "Precisión",  2),
    "ctrl":("prop_inertion", "Handling",    "Ergonomía",  3),
    "mag": ("prop_ammo_size","Magazine",    "Cargador",   4),
    "fia": ("prop_reliability","Reliability","Fiabilidad",5),
    "dur": ("prop_durability","Durability", "Durabilidad",6),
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
        return "inv_weight = +0.01"  # marcador: el efecto real es script
    return ""

# ---------- A. items chips T2-T5 + upgrades + effect sections ----------
p = 'gamedata/configs/items/items/items_roguelike_chips.ltx'
src = open(p, encoding='utf-8').read()
out = []
out.append("\n;;--=========================================================\n")
out.append(";;-- F5: TIERS DE CHIPS (T2-T5) y UPGRADES ASOCIADOS\n")
out.append(";;-- T1 = secciones base existentes. T2-T5 heredan del base.\n")
out.append(";;-- Cada chip es una upgrade del engine (known=1, costo 0):\n")
out.append(";;-- se instala arrastrando el chip sobre el arma (add_upgrade).\n")
out.append(";;--=========================================================\n")

for typ, (prop, en, es, cell) in TYPES.items():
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
        out.append(";;-- Upgrade del chip %s T%d\n" % (es, tier))
        out.append("[%s]\n" % up)
        out.append("known                   = 1\n")
        out.append("effects                 =\n")
        out.append("section                 = %s\n" % sect)
        out.append("property                = %s\n" % prop)
        out.append("cost                    = 0\n")
        out.append("name                    = %s\n" % chip)
        out.append("description             = %s_description\n" % chip)
        out.append("icon                    = ui_inGame2_upgrade_unavailable\n")
        out.append("effect_functor          = inventory_upgrades.effect_functor_a\n")
        out.append("effect_parameter        = something_here\n\n")
        out.append("[%s]\n" % sect)
        out.append("cost = 0\n")
        out.append(effect_lines(typ, tier) + "\n\n")

open(p, 'w', encoding='utf-8', newline='\r\n').write(src + "".join(out))
print("LTX chips+upgrades generado")

# ---------- B. strings ----------
EN_NAME = {"dmg": "Damage", "rof": "Fire rate", "acc": "Precision", "ctrl": "Handling",
           "mag": "Magazine", "fia": "Reliability", "dur": "Durability"}
ES_NAME = {"dmg": "Daño", "rof": "Cadencia", "acc": "Precisión", "ctrl": "Ergonomía",
           "mag": "Cargador", "fia": "Fiabilidad", "dur": "Durabilidad"}
EN_DESC = {
    "dmg": "Weapon chip: increases bullet impulse and velocity. Drag it onto a weapon to install. (Max 10 chips per weapon)",
    "rof": "Weapon chip: increases rate of fire. Drag it onto a weapon to install. (Max 10 chips per weapon)",
    "acc": "Weapon chip: reduces dispersion and recoil. Drag it onto a weapon to install. (Max 10 chips per weapon)",
    "ctrl": "Weapon chip: improves handling while moving. Drag it onto a weapon to install. (Max 10 chips per weapon)",
    "mag": "Weapon chip: increases magazine capacity. Drag it onto a weapon to install. (Max 10 chips per weapon)",
    "fia": "Weapon chip: reduces misfire probability. Drag it onto a weapon to install. (Max 10 chips per weapon)",
    "dur": "Polyvalent chip (weapon or armor): slowly regenerates condition of the item with an installed chip. Drag it onto the item. (Max 10 chips per item)",
}
ES_DESC = {
    "dmg": "Chip de arma: aumenta el impulso de bala y la velocidad del proyectil. Arrástralo sobre un arma para instalarlo. (Máx. 10 chips por arma)",
    "rof": "Chip de arma: aumenta el ritmo de tiro. Arrástralo sobre un arma para instalarlo. (Máx. 10 chips por arma)",
    "acc": "Chip de arma: reduce la dispersión y el retroceso. Arrástralo sobre un arma para instalarlo. (Máx. 10 chips por arma)",
    "ctrl": "Chip de arma: mejora el manejo en movimiento. Arrástralo sobre un arma para instalarlo. (Máx. 10 chips por arma)",
    "mag": "Chip de arma: aumenta la capacidad del cargador. Arrástralo sobre un arma para instalarlo. (Máx. 10 chips por arma)",
    "fia": "Chip de arma: reduce la probabilidad de atasco. Arrástralo sobre un arma para instalarlo. (Máx. 10 chips por arma)",
    "dur": "Chip polivalente (arma o armadura): regenera lentamente la condición del item con chip instalado. Arrástralo sobre el item. (Máx. 10 chips por item)",
}
MSG_EN = {
    "roguelike_chip_installed": "Chip instalado en el arma.",
    "roguelike_chip_max": "El arma ya tiene el máximo de 10 chips.",
    "roguelike_chip_duplicate": "Ese chip ya está instalado en el arma.",
    "roguelike_chip_fail": "No se pudo instalar el chip.",
}
MSG_ES = dict(MSG_EN)

for lang, names, descs, msgs in (("eng", EN_NAME, EN_DESC, MSG_EN), ("spa", ES_NAME, ES_DESC, MSG_ES)):
    p = 'gamedata/configs/text/%s/string_roguelike.xml' % lang
    s = open(p, encoding='utf-8').read()
    blocks = []
    for typ in TYPES:
        for tier in TIERS:
            sec = chip_sec(typ, tier)
            if lang == "eng":
                name = "%s Chip T%d" % (names[typ], tier)
            else:
                name = "Chip de %s T%d" % (names[typ], tier)
            desc = "%s (Tier %d)" % (descs[typ], tier)
            pat_name = re.compile(r'(<string id="%s">\s*<text>)(.*?)(</text>)' % sec, re.S)
            pat_desc = re.compile(r'(<string id="%s_description">\s*<text>)(.*?)(</text>)' % sec, re.S)
            if pat_name.search(s):
                s = pat_name.sub(lambda m: m.group(1) + name + m.group(3), s)
            else:
                blocks.append('  <string id="%s">\n    <text>%s</text>\n  </string>' % (sec, name))
            if pat_desc.search(s):
                s = pat_desc.sub(lambda m: m.group(1) + desc + m.group(3), s)
            else:
                blocks.append('  <string id="%s_description">\n    <text>%s</text>\n  </string>' % (sec, desc))
    for k, v in msgs.items():
        blocks.append('  <string id="%s">\n    <text>%s</text>\n  </string>' % (k, v))
    s = s.replace('</string_table>', "\n".join(blocks) + "\n</string_table>")
    open(p, 'w', encoding='utf-8', newline='\r\n').write(s)
    print(lang, "strings ok")
