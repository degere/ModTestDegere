# -*- coding: utf-8 -*-
import io
from luaparser import ast

def read(p): return io.open(p, encoding='latin-1', newline='').read()
def write(p, s): io.open(p, 'w', encoding='latin-1', newline='').write(s)
def ins_after(src, anchor, ins):
    assert src.count(anchor) == 1, 'anchor no unico: ' + anchor[:60]
    return src.replace(anchor, anchor + ins)

CR = '\r\n'

# --- XML (ambos): elemento de texto encima del money del player window ---
xp_el = ('\t\t' + CR
 + '\t\t<roguelike_xp x="21" y="63" width="180" height="14">' + CR
 + '\t\t\t<text align="l" font="letterica16" color="ui_2"/>' + CR
 + '\t\t</roguelike_xp>' + CR)
for p in ['gamedata/configs/ui/ui_inventory.xml',
          'gamedata/configs/ui/ui_inventory_16.xml']:
    s = read(p)
    anchor16 = '\t\t<money x="140" y="80" width="104" height="22">'
    anchor = '\t\t<money x="50" y="80" width="130" height="22">'
    a = anchor if anchor in s else anchor16
    assert s.count(a) >= 1, p
    s = s.replace(a, xp_el + a, 1)
    write(p, s)
    print('XML patched', p)

# --- Script: init y update de la barra ---
p = 'gamedata/scripts/ui_inventory.script'
s = read(p)
s = ins_after(s,
  'self.player_money             = xml:InitTextWnd("player:money", self.player_dialog)' + CR,
  '\tself.player_roguelike_xp      = xml:InitTextWnd("player:roguelike_xp", self.player_dialog)' + CR)

L = []
L.append('\t-- Barra de XP del modo Roguelike (encima de la linea de dinero)')
L.append('\tlocal rl_xp_text = nil')
L.append('\tpcall(function()')
L.append('\t\tif (roguelike_core and roguelike_core.is_mode_active and roguelike_core.is_mode_active()')
L.append('\t\t\tand roguelike_progression and roguelike_progression.xp_progress) then')
L.append('\t\t\tlocal cur, need, lvl = roguelike_progression.xp_progress()')
L.append('\t\t\tlocal total = 20')
L.append('\t\t\tlocal filled = math.floor(total * cur / need)')
L.append('\t\t\tif filled > total then filled = total end')
L.append('\t\t\tlocal bar = string.format("%c[255,200,160,60]%s%c[255,80,80,80]%s",')
L.append('\t\t\t\tstring.rep("|", filled), string.rep("|", total - filled))')
L.append('\t\t\trl_xp_text = game.translate_string("roguelike_ui_level") .. " " .. lvl .. "   " .. bar .. "  " .. cur .. "/" .. need .. " XP"')
L.append('\t\tend')
L.append('\tend)')
L.append('\tif rl_xp_text then')
L.append('\t\tself.player_roguelike_xp:Show(true)')
L.append('\t\tself.player_roguelike_xp:SetText( rl_xp_text )')
L.append('\telse')
L.append('\t\tself.player_roguelike_xp:Show(false)')
L.append('\tend')
block = CR.join(L) + CR

s = ins_after(s,
  '\tself.player_money:SetText( actor:money() .. " RU" )' + CR,
  block)
ast.parse(s)
write(p, s)
print('script patched y validado,', len(s), 'bytes')
