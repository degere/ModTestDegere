import re, os, glob

VANILLA = "D:/Anomaly-1.5.3-Full.2/tools/_unpacked/configs/items/"
OUT_W = 'gamedata/configs/items/weapons/w_zzz_roguelike_fix.ltx'
OUT_O = 'gamedata/configs/items/outfits/o_zzz_roguelike_fix.ltx'

# Expresion: linea "upgrades = valor" NO comentada
UPGRADES_RE = re.compile(r'^(\s*)upgrades(\s*)=(\s*)(.+?)\s*$')
SECTION_RE = re.compile(r'^\s*\[([^\]]+)\]')

def process(pattern, out_path, tag):
    entries = []  # (seccion, valor_original_upgrades)
    for path in sorted(glob.glob(VANILLA + pattern)):
        if 'zzz_roguelike' in path:
            continue
        cur_section = None
        for line in open(path, encoding='utf-8', errors='replace'):
            line = line.rstrip('\r\n')
            m = SECTION_RE.match(line)
            if m:
                cur_section = m.group(1).strip()
                continue
            if cur_section is None:
                continue
            stripped = line.strip()
            if not stripped or stripped.startswith(';') or stripped.startswith('--'):
                continue
            m = UPGRADES_RE.match(line)
            if m:
                value = m.group(4).strip()
                if value and 'roguelike_chip_group' not in value:
                    entries.append((cur_section, value))
    # deduplicar por seccion (ultima cuenta; en la fusions ltx gana la ultima definición)
    seen = {}
    for sec, val in entries:
        seen[sec] = val
    with open(out_path, 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(';;--=========================================================\n')
        f.write(f';;-- F5 AUTO-GENERADO ({tag}): agregar roguelike_chip_group\n')
        f.write(';;-- a la linea upgrades de cada item para que el engine\n')
        f.write(';;-- registre las upgrades de chips al cargar el root.\n')
        f.write(';;-- No editar a mano: regenerar con tools/gen_f5_item_upgrades.py\n')
        f.write(';;--=========================================================\n')
        for sec, val in seen.items():
            f.write(f'[{sec}]\n')
            f.write(f'upgrades = {val}, roguelike_chip_group\n\n')
    print(f'{out_path}: {len(seen)} secciones')

process('weapons/w_*.ltx', OUT_W, 'armas')
process('outfits/o_*.ltx', OUT_O, 'armaduras')
