import re

LTX = 'gamedata/configs/items/items/items_roguelike_chips.ltx'
s = open(LTX, encoding='utf-8').read()

# 1. Reemplazar functors vanilla por los propios del mod
s = s.replace('precondition_functor    = inventory_upgrades.precondition_functor_a',
              'precondition_functor    = roguelike_chips.up_precondition')
s = s.replace('effect_functor          = inventory_upgrades.effect_functor_a',
              'effect_functor          = roguelike_chips.up_effect')
s = s.replace('prereq_functor          = inventory_upgrades.prereq_functor_a',
              'prereq_functor          = roguelike_chips.up_prereq')
s = s.replace('prereq_tooltip_functor  = inventory_upgrades.prereq_tooltip_functor_a',
              'prereq_tooltip_functor  = roguelike_chips.up_prereq')

# 2. Corregir property inválida prop_damage -> prop_bullet_speed
s = s.replace('property                = prop_damage',
              'property                = prop_bullet_speed')

# 3. Agregar root fake + group al final para registrar las upgrades globalmente
upgrades = []
for m in re.finditer(r'^\[(roguelike_up_\w+)\]$', s, re.M):
    name = m.group(1)
    if not name.endswith(('_t1','_t2','_t3','_t4','_t5')) or '_sect_' in name:
        continue
    upgrades.append(name)

# filtrar solo las upgrades (no las sect)
upgrades = [u for u in upgrades if not u.startswith('roguelike_up_sect')]

if '[roguelike_chip_root]' not in s:
    s += '\n\n;;--=========================================================\n'
    s += ';;-- F5 FIX: root fake para registrar las upgrades globalmente\n'
    s += ';;-- Sin esto, add_upgrade falla porque el manager no las carga.\n'
    s += ';;--=========================================================\n'
    s += '[roguelike_chip_root]\n'
    s += 'upgrades       = roguelike_chip_group\n'
    s += 'upgrade_scheme = 0, 0\n\n'
    s += '[roguelike_chip_group]\n'
    s += 'elements = ' + ', '.join(upgrades) + '\n'

open(LTX, 'w', encoding='utf-8', newline='\r\n').write(s)
print(f'OK: {len(upgrades)} upgrades registradas en el group')
print('Functors reemplazados:', s.count('roguelike_chips.up_'))
