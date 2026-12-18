import re
from PIL import Image

# ---------- 1. LTX: rep -> wpnheal ----------
p = 'gamedata/configs/items/items/items_roguelike_chips.ltx'
s = open(p, encoding='utf-8').read()
s = s.replace("roguelike_up_sect_rep", "roguelike_up_sect_wpnheal")
s = s.replace("roguelike_up_rep", "roguelike_up_wpnheal")
s = s.replace("roguelike_chip_rep", "roguelike_chip_wpnheal")
s = s.replace(";;-- F5: CHIP DE ARREGLO (rep)", ";;-- F5: CHIP DE ARREGLO (wpnheal)")
s = s.replace(";;-- Chip de arreglo T", ";;-- CHIP_WPNHEAL T")
open(p, 'w', encoding='utf-8', newline='\r\n').write(s)
print("LTX wpnheal OK")

# ---------- 2. strings: ids y nombres ----------
for lang in ("eng", "spa"):
    p = 'gamedata/configs/text/%s/string_roguelike.xml' % lang
    s = open(p, encoding='utf-8').read()
    s = s.replace('id="roguelike_chip_rep', 'id="roguelike_chip_wpnheal')
    # nombres: CHIP_WPNHEAL Tn
    for tier in [1, 2, 3, 4, 5]:
        sec = "roguelike_chip_wpnheal" if tier == 1 else "roguelike_chip_wpnheal_t%d" % tier
        pat = re.compile(r'(<string id="%s">\s*<text>)(.*?)(</text>)' % sec, re.S)
        if pat.search(s):
            s = pat.sub(lambda m: m.group(1) + "CHIP_WPNHEAL T%d" % tier + m.group(3), s)
    open(p, 'w', encoding='utf-8', newline='\r\n').write(s)
    print(lang, "strings wpnheal OK")

# strings extra para el taller: reparacion con chip
for lang, no_chip, btn in (
    ("eng", "You have no CHIP_WPNHEAL in your inventory.", "Repair with chip"),
    ("spa", "No tenés CHIP_WPNHEAL en el inventario.", "Arreglar con chip"),
):
    p = 'gamedata/configs/text/%s/string_roguelike.xml' % lang
    s = open(p, encoding='utf-8').read()
    block = ('  <string id="roguelike_chip_no_heal">\n    <text>%s</text>\n  </string>\n'
             '  <string id="roguelike_repair_chip_btn">\n    <text>%s</text>\n  </string>\n') % (no_chip, btn)
    if 'roguelike_chip_no_heal' not in s:
        s = s.replace('</string_table>', block + '</string_table>')
        open(p, 'w', encoding='utf-8', newline='\r\n').write(s)
    print(lang, "strings taller OK")

# ---------- 3. craft.ltx: rep -> wpnheal ----------
p = 'gamedata/configs/items/settings/craft.ltx'
s = open(p, encoding='utf-8').read()
s = s.replace("roguelike_chip_rep", "roguelike_chip_wpnheal")
s = s.replace(";-- Roguelike F5: craft 5:1 chip de arreglo", ";-- Roguelike F5: craft 5:1 CHIP_WPNHEAL")
open(p, 'w', encoding='utf-8', newline='\r\n').write(s)
print("craft wpnheal OK")

# ---------- 4. atlas: celda 7 con Chip_WPNHEAL.png ----------
order = ["DMG", "ROF", "ACC", "CTRL", "MAG", "FIA", "DUR"]
cell = 50
atlas = Image.new("RGBA", (512, 64), (0, 0, 0, 0))
for i, name in enumerate(order):
    im = Image.open("D:/Sd para stalker/Chip_%s.png" % name).convert("RGBA")
    im = im.resize((cell, cell), Image.LANCZOS)
    atlas.paste(im, (i * cell, 0), im)
rep = Image.open("D:/Sd para stalker/Chip_WPNHEAL.png").convert("RGBA")
rep = rep.resize((cell, cell), Image.LANCZOS)
atlas.paste(rep, (7 * cell, 0), rep)
atlas.save("gamedata/textures/ui/ui_roguelike_chips.dds")
print("atlas con Chip_WPNHEAL.png OK")
