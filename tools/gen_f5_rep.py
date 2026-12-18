import re
from PIL import Image, ImageDraw

# ---------- 1. LTX: chip rep T1-T5 + upgrades ----------
p = 'gamedata/configs/items/items/items_roguelike_chips.ltx'
src = open(p, encoding='utf-8').read()
out = []
out.append("\n;;--=========================================================\n")
out.append(";;-- F5: CHIP DE ARREGLO (rep) - reparacion de condicion\n")
out.append(";;--=========================================================\n")
COSTS = {1: 2500, 2: 6000, 3: 12000, 4: 24000, 5: 50000}
for tier in [1, 2, 3, 4, 5]:
    sec = "roguelike_chip_rep" if tier == 1 else "roguelike_chip_rep_t%d" % tier
    out.append(";;-- Chip de arreglo T%d\n" % tier)
    out.append("[%s]:roguelike_chip_base\n" % sec)
    out.append("inv_name                                             = %s\n" % sec)
    out.append("inv_name_short                                       = %s\n" % sec)
    out.append("description                                          = %s_description\n" % sec)
    out.append("cost                                                 = %d\n" % COSTS[tier])
    out.append("inv_grid_x                                           = 7\n")
    out.append("inv_grid_y                                           = 0\n\n")
for tier in [1, 2, 3, 4, 5]:
    up = "roguelike_up_rep_t%d" % tier
    sect = "roguelike_up_sect_rep_t%d" % tier
    chip = "roguelike_chip_rep" if tier == 1 else "roguelike_chip_rep_t%d" % tier
    out.append("[%s]\n" % up)
    out.append("scheme_index            = 0, 0\n")
    out.append("known                   = 1\n")
    out.append("effects                 =\n")
    out.append("section                 = %s\n" % sect)
    out.append("property                = prop_durability\n")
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
    out.append("inv_weight = +0.01\n\n")  # marcador: efecto real por script
open(p, 'w', encoding='utf-8', newline='\r\n').write(src + "".join(out))
print("LTX rep OK")

# ---------- 2. strings ----------
for lang, name_fmt, desc in (
    ("eng", "Repair Kit Chip T%d", "Weapon chip: fully repairs the weapon on install and slowly regenerates its condition over time. Drag it onto a weapon. (Max 10 chips per weapon)"),
    ("spa", "Chip de Arreglo T%d", "Chip de arma: repara por completo el arma al instalarlo y regenera su condicion lentamente. Arrástralo sobre un arma. (Máx. 10 chips por arma)"),
):
    p = 'gamedata/configs/text/%s/string_roguelike.xml' % lang
    s = open(p, encoding='utf-8').read()
    blocks = []
    for tier in [1, 2, 3, 4, 5]:
        sec = "roguelike_chip_rep" if tier == 1 else "roguelike_chip_rep_t%d" % tier
        blocks.append('  <string id="%s">\n    <text>%s</text>\n  </string>' % (sec, name_fmt % tier))
        blocks.append('  <string id="%s_description">\n    <text>%s (Tier %d)</text>\n  </string>' % (sec, desc, tier))
    s = s.replace('</string_table>', "\n".join(blocks) + "\n</string_table>")
    open(p, 'w', encoding='utf-8', newline='\r\n').write(s)
    print(lang, "strings rep OK")

# ---------- 3. recetas craft 5:1 para rep ----------
p = 'gamedata/configs/items/settings/craft.ltx'
src = open(p, encoding='utf-8').read()
recipes = []
for tier in range(1, 5):
    base = "roguelike_chip_rep" if tier == 1 else "roguelike_chip_rep_t%d" % tier
    result = "roguelike_chip_rep_t%d" % (tier + 1)
    recipes.append("x_%s = 1, recipe_roguelike_0, %s, 4, %s, 1\n" % (result, base, base))
anchor = "\n[5]\n"
assert anchor in src
src = src.replace(anchor, "\n;-- Roguelike F5: craft 5:1 chip de arreglo\n" + "".join(recipes) + anchor, 1)
open(p, 'w', encoding='utf-8', newline='\r\n').write(src)
print("craft rep OK")

# ---------- 4. icono rep: celda 7 del atlas ----------
# regenerar atlas con los 7 PNG del jugador + icono rep generado
order = ["DMG", "ROF", "ACC", "CTRL", "MAG", "FIA", "DUR"]
cell = 50
atlas = Image.new("RGBA", (512, 64), (0, 0, 0, 0))
for i, name in enumerate(order):
    im = Image.open("D:/Sd para stalker/Chip_%s.png" % name).convert("RGBA")
    im = im.resize((cell, cell), Image.LANCZOS)
    atlas.paste(im, (i * cell, 0), im)

# icono rep: tarjeta SD cian con "R"
rep = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
d = ImageDraw.Draw(rep)
d.rounded_rectangle([6, 4, 43, 46], radius=4, fill=(40, 200, 220, 255), outline=(20, 120, 140, 255))
d.rectangle([14, 4, 34, 12], fill=(20, 120, 140, 255))  # muesca superior
d.rectangle([12, 30, 37, 42], fill=(220, 250, 255, 255))  # zona contactos
d.text((22, 16), "R", fill=(255, 255, 255, 255))
atlas.paste(rep, (7 * cell, 0), rep)
atlas.save("gamedata/textures/ui/ui_roguelike_chips.dds")
print("atlas 8 celdas OK")
