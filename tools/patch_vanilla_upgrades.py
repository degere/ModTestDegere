"""Parchea los ltx vanilla del juego para agregar roguelike_chip_group
a la linea 'upgrades' de cada arma (w_*.ltx) y armadura (o_*.ltx).

Razón: el parser de Anomaly prohíbe secciones duplicadas entre archivos,
así que no se puede override por archivo nuevo. Se edita el vanilla en el
disco (con backup .roguelike_bak para desinstalar).

Uso: python tools/patch_vanilla_upgrades.py "D:\\Anomaly-1.5.3-Full.2"
Idempotente: no parchea dos veces.
"""
import sys, re, os, shutil

game = sys.argv[1] if len(sys.argv) > 1 else "D:/Anomaly-1.5.3-Full.2"
GROUP = "roguelike_chip_group"

UPGRADES_RE = re.compile(r'^(\s*upgrades\s*=\s*)(.+?)(\s*)$', re.IGNORECASE)

patched = 0
backed_up = 0
for subdir, pattern in (("weapons", "w_"), ("outfits", "o_")):
    folder = os.path.join(game, "gamedata", "configs", "items", subdir)
    if not os.path.isdir(folder):
        continue
    for fname in os.listdir(folder):
        if not (fname.startswith(pattern) and fname.endswith(".ltx")):
            continue
        path = os.path.join(folder, fname)
        bak = path + ".roguelike_bak"
        with open(path, encoding='utf-8', errors='replace') as f:
            text = f.read()
        if GROUP in text:
            continue  # ya parcheado
        if not os.path.exists(bak):
            shutil.copy2(path, bak)
            backed_up += 1
        out_lines = []
        changed = False
        for line in text.split('\n'):
            stripped = line.strip()
            if stripped and not stripped.startswith((';', '--')):
                m = UPGRADES_RE.match(line)
                if m and GROUP not in m.group(2):
                    line = m.group(1) + m.group(2).rstrip() + ', ' + GROUP + m.group(3)
                    changed = True
            out_lines.append(line)
        if changed:
            with open(path, 'w', encoding='utf-8', newline='\r\n') as f:
                f.write('\n'.join(out_lines))
            patched += 1

print(f"Parcheados: {patched} archivos | Backups creados: {backed_up}")
