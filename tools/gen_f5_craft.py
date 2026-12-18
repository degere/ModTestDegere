import re

VANILLA = "D:/Anomaly-1.5.3-Full.2/tools/_unpacked/"
TYPES = ["dmg", "rof", "acc", "ctrl", "mag", "fia", "dur"]

def chip_sec(typ, tier):
    return "roguelike_chip_%s" % typ if tier == 1 else "roguelike_chip_%s_t%d" % (typ, tier)

# ---------- 1. craft.ltx: recetas 5:1 en seccion [4] (Upgrade parts) ----------
p = VANILLA + "configs/items/settings/craft.ltx"
src = open(p, encoding='utf-8').read()
recipes = ["\n;-- Roguelike F5: craft 5:1 de chips (mismo tipo y tier -> tier superior)\n"]
for typ in TYPES:
    for tier in range(1, 5):  # T1->T2 ... T4->T5
        src_base = chip_sec(typ, tier)
        result = chip_sec(typ, tier + 1)
        # dos componentes de la MISMA seccion (4+1); el patch de ui_workshop
        # los fusiona en un componente de 5
        recipes.append(
            "x_%s = 1, recipe_roguelike_0, %s, 4, %s, 1\n" % (result, src_base, src_base))
block = "".join(recipes)
anchor = "\n[5]\n"
assert anchor in src, "no se encontro seccion [5]"
src = src.replace(anchor, block + anchor, 1)
open('gamedata/configs/items/settings/craft.ltx', 'w', encoding='utf-8', newline='\r\n').write(src)
print("craft.ltx override OK")

# ---------- 2. ui_workshop.script: merge de componentes + recipe tier propio ----------
p = VANILLA + "scripts/ui_workshop.script"
s = open(p, encoding='utf-8').read()

# 2a. tier de receta propio siempre disponible (no toca el balance vanilla)
anchor2 = '\t\t["recipe_ammo_0"]     = true,\n'
assert anchor2 in s, "anchor recipes_items no encontrado"
s = s.replace(anchor2, anchor2 + '\t\t["recipe_roguelike_0"] = true,\n', 1)

# 2b. fusionar componentes de la MISMA seccion en LoadRecipes.
# Anchor: fin del bloque del componente 4, justo antes del cierre del if #t.
anchor3 = '''					printe("! UIWorkshopCraft:LoadRecipes() | componenet section [%s] not found for [%s] recipe!", tostring(t[9]), id)
				end
			end
'''
assert anchor3 in s, "anchor componente 4 no encontrado"
merge = '''					printe("! UIWorkshopCraft:LoadRecipes() | componenet section [%s] not found for [%s] recipe!", tostring(t[9]), id)
				end
			end
			-- Roguelike F5: fusionar componentes de la MISMA seccion
			-- (craft 5:1: 4+1 del mismo chip -> componente unico de 5).
			-- Sin esto, Craft() releasing por componente independiente
			-- consumiria 4 en vez de 5.
			local merged = {}
			for ci = 1, 4 do
				local comp = self.recipes[ind][x][ci]
				if comp then
					local found = false
					for mj = 1, #merged do
						if merged[mj][1] == comp[1] then
							merged[mj][2] = merged[mj][2] + comp[2]
							found = true
							break
						end
					end
					if not found then
						merged[#merged + 1] = { comp[1], comp[2] }
					end
				end
			end
			self.recipes[ind][x][1] = nil
			self.recipes[ind][x][2] = nil
			self.recipes[ind][x][3] = nil
			self.recipes[ind][x][4] = nil
			for ci = 1, #merged do
				self.recipes[ind][x][ci] = merged[ci]
			end
'''
s = s.replace(anchor3, merge, 1)
open('gamedata/scripts/ui_workshop.script', 'w', encoding='utf-8', newline='\r\n').write(s)
print("ui_workshop.script override OK")
