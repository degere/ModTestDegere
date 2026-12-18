import re

LTX = 'gamedata/configs/items/items/items_roguelike_chips.ltx'
s = open(LTX, encoding='utf-8').read()

TYPES = ['dmg', 'rof', 'acc', 'ctrl', 'mag', 'fia', 'dur', 'wpnheal']

def repl(m):
    typ, tier = m.group(1), int(m.group(2))
    idx = TYPES.index(typ) if typ in TYPES else 0
    return f'scheme_index            = {idx}, {tier}'

# solo dentro de secciones [roguelike_up_<tipo>_t<tier>] (no _sect_)
pattern = re.compile(r'(\[roguelike_up_(?!sect_)(\w+?)_t(\d)\]\n)scheme_index            = 0, 0')

def repl2(m):
    header, typ, tier = m.group(1), m.group(2), int(m.group(3))
    idx = TYPES.index(typ) if typ in TYPES else 0
    return header + f'scheme_index            = {idx}, {tier}'

s2, n = pattern.subn(repl2, s)
open(LTX, 'w', encoding='utf-8', newline='\r\n').write(s2)
print(f'scheme_index unica asignada a {n} upgrades')
