import re

VANILLA = "D:/Anomaly-1.5.3-Full.2/tools/_unpacked/"

# ---------- 1. XML: botón btn_repair_chip junto a btn_repair ----------
for fname in ("ui_workshop.xml", "ui_workshop_16.xml"):
    src = open(VANILLA + "configs/ui/" + fname, encoding='utf-8').read()
    # localizar el bloque btn_repair que tiene texto ui_mm_repair
    pat = re.compile(r'(<btn_repair x="(\d+)" y="(\d+)" width="(\d+)" height="(\d+)">\s*'
                     r'<text[^>]*>ui_mm_repair</text>\s*<texture>[^<]*</texture>\s*</btn_repair>)')
    m = pat.search(src)
    assert m, fname
    x, y = int(m.group(2)), int(m.group(3))
    chip = ('\n\t\t\t<btn_repair_chip x="%d" y="%s" width="140" height="26">\n'
            '\t\t\t\t<text r="150" g="150" b="150" font="letterica16" align="c">roguelike_repair_chip_btn</text>\n'
            '\t\t\t\t<texture>ui_button_ordinary</texture>\n'
            '\t\t\t</btn_repair_chip>') % (x - 149, m.group(3))
    src = src[:m.end()] + chip + src[m.end():]
    open('gamedata/configs/ui/' + fname, 'w', encoding='utf-8', newline='\r\n').write(src)
    print(fname, "OK")

# ---------- 2. ui_workshop.script: Init3tButton + callback + RepairWithChip ----------
p = VANILLA + "scripts/ui_workshop.script"
# partir del override ya parcheado (merge + no-cierre) para no perder cambios
s = open('gamedata/scripts/ui_workshop.script', encoding='cp1252').read()

anchor_init = '\tself.btn_repair = xml:Init3tButton("workshop:repair:btn_repair", self)\n\tself:Register(self.btn_repair, "button_repair")\n'
assert anchor_init in s, "anchor init btn_repair"
s = s.replace(anchor_init, anchor_init +
    '\tself.btn_repair_chip = xml:Init3tButton("workshop:repair:btn_repair_chip", self)\n'
    '\tself:Register(self.btn_repair_chip,"button_repair_chip")\n', 1)

anchor_cb = 'self:AddCallback("button_repair",'
idx = s.find(anchor_cb)
assert idx >= 0
line_end = s.find('\n', idx)
s = s[:line_end+1] + '\tself:AddCallback("button_repair_chip", ui_events.BUTTON_CLICKED, self.RepairWithChip, self)\n' + s[line_end+1:]

anchor_fn = 'function UIWorkshopRepair:Repair()'
assert anchor_fn in s
new_fn = '''function UIWorkshopRepair:RepairWithChip()
	local obj = self.CC["inventory"]:GetCell_Selected(true)
	if not obj then return end
	local is_wpn = false
	pcall(function() is_wpn = IsWeapon(obj) end)
	if not is_wpn then return end

	-- buscar CHIP_WPNHEAL (cualquier tier) en el inventario del actor
	local chip = nil
	pcall(function()
		db.actor:iterate_inventory(function(o)
			if o and o:section() and o:section():find("^roguelike_chip_wpnheal") then
				chip = o
			end
			return false
		end, db.actor)
	end)
	if not chip then
		pcall(function()
			actor_menu.set_msg(1, game.translate_string("roguelike_chip_no_heal"), 3)
		end)
		return
	end

	obj:set_condition(1)
	alife_release(chip)
	actor_effects.play_item_fx("craft_dummy")
	self:Close()
end

'''
s = s.replace(anchor_fn, new_fn + anchor_fn, 1)
open('gamedata/scripts/ui_workshop.script', 'w', encoding='cp1252', newline='\r\n').write(s)
print("ui_workshop.script RepairWithChip OK")
