"""Aplica el parche de API nativa de stats de arma al repo de Anomaly.
Anomaly ya tiene metodos C++ publicos para casi todo (SetHitPower, SetRealRPM,
SetFireDispersionScript, SetAmmoMagSize, cam_recoil publico). Solo falta:
setters de misfire probabilities y wrappers bullet speed.
Usage: python tools/apply_anomaly_engine_patch.py
"""
import sys

ROOT = 'extern/xray-anomaly/'

def edit(path, old, new, count=1):
    full = ROOT + path
    s = open(full, encoding='utf-8').read()
    if old not in s:
        print(f'FALLO anchor en {path}: {old[:70]!r}')
        sys.exit(1)
    s = s.replace(old, new, count)
    open(full, 'w', encoding='utf-8', newline='').write(s)
    print(f'OK {path}')

# 1. Weapon.h: metodos script_* publicos en CWeapon.
# Anchor: los setters de misfire conditions existentes (formato Anomaly con tabs)
edit('src/xrGame/Weapon.h',
"""\t// Setters
\tvoid SetMisfireStartCondition(float val)
\t{
\t\tmisfireStartCondition = val;
\t};
""",
"""\t// Setters
\tvoid SetMisfireStartCondition(float val)
\t{
\t\tmisfireStartCondition = val;
\t};

\t// === Script API para mods (roguelike chips) ===
\tvoid SetMisfireStartProbability(float val) { misfireStartProbability = val; }
\tfloat GetMisfireStartProbability() const { return misfireStartProbability; }
\tvoid SetMisfireEndProbability(float val) { misfireEndProbability = val; }
\tfloat GetMisfireEndProbability() const { return misfireEndProbability; }
\tvoid script_add_hit_power(float delta) {
\t\tSetHitPower(GetHitPower() + delta);
\t\tSetHitPowerCritical(GetHitPowerCritical() + delta);
\t}
\tfloat script_get_hit_power() const { return GetHitPower(); }
\tvoid script_set_rpm(float rpm) { if (rpm > 0.0f) SetRealRPM(rpm); }
\tfloat script_get_rpm() const { return RealRPMScript(); }
\tvoid script_set_dispersion(float val) { SetFireDispersionScript(val); }
\tfloat script_get_dispersion() const { return GetFireDispersionScript(); }
\tvoid script_add_recoil(float delta) {
\t\tcam_recoil.Dispersion += delta;
\t\tzoom_cam_recoil.Dispersion += delta;
\t}
\tvoid script_set_bullet_speed(float val) { SetBulletSpeed(val); }
\tfloat script_get_bullet_speed() { return GetBulletSpeed(); }
\tvoid script_add_mag_size(int delta) {
\t\tSetAmmoMagSize(GetAmmoMagSize() + delta);
\t}
""")

# 2. script_game_object.h: declarations de wrappers
edit('src/xrGame/script_game_object.h',
"""	void IterateInstalledUpgrades(const ::luabind::functor<bool>& functor);
	bool WeaponInGrenadeMode();""",
"""    void IterateInstalledUpgrades(luabind::functor<void> functor);
    bool WeaponInGrenadeMode();

    // === Script API para mods: stats de arma en runtime (roguelike chips) ===
    void AddHitPower(float delta);
    float GetHitPower() const;
    void SetWeaponRPM(float rpm);
    float GetWeaponRPM() const;
    void SetWeaponDispersion(float val);
    float GetWeaponDispersion() const;
    void AddWeaponRecoil(float delta);
    void SetWeaponMisfire(float start_prob, float end_prob);
    float GetWeaponMisfireStart() const;
    float GetWeaponMisfireEnd() const;
    void SetWeaponBulletSpeed(float val);
    float GetWeaponBulletSpeed();
    void AddWeaponMagSize(int delta);""")

# 3. script_game_object_inventory_owner.cpp: implementaciones de wrappers
edit('src/xrGame/script_game_object_inventory_owner.cpp',
"""bool CScriptGameObject::HasUpgrade(LPCSTR upgrade)
{""",
"""// ---------------------------------------------------------------------------
// Script API para mods: stats de arma en runtime (roguelike chips).
// Usa los metodos publicos existentes de CWeapon de Anomaly.
// ---------------------------------------------------------------------------
void CScriptGameObject::AddHitPower(float delta)
{
    CWeapon* wpn = smart_cast<CWeapon*>(&object());
    if (wpn) wpn->script_add_hit_power(delta);
}

float CScriptGameObject::GetHitPower() const
{
    CWeapon* wpn = smart_cast<CWeapon*>(&object());
    return wpn ? wpn->script_get_hit_power() : 0.0f;
}

void CScriptGameObject::SetWeaponRPM(float rpm)
{
    CWeapon* wpn = smart_cast<CWeapon*>(&object());
    if (wpn) wpn->script_set_rpm(rpm);
}

float CScriptGameObject::GetWeaponRPM() const
{
    CWeapon* wpn = smart_cast<CWeapon*>(&object());
    return wpn ? wpn->script_get_rpm() : 0.0f;
}

void CScriptGameObject::SetWeaponDispersion(float val)
{
    CWeapon* wpn = smart_cast<CWeapon*>(&object());
    if (wpn) wpn->script_set_dispersion(val);
}

float CScriptGameObject::GetWeaponDispersion() const
{
    CWeapon* wpn = smart_cast<CWeapon*>(&object());
    return wpn ? wpn->script_get_dispersion() : 0.0f;
}

void CScriptGameObject::AddWeaponRecoil(float delta)
{
    CWeapon* wpn = smart_cast<CWeapon*>(&object());
    if (wpn) wpn->script_add_recoil(delta);
}

void CScriptGameObject::SetWeaponMisfire(float start_prob, float end_prob)
{
    CWeapon* wpn = smart_cast<CWeapon*>(&object());
    if (wpn)
    {
        wpn->SetMisfireStartProbability(start_prob);
        wpn->SetMisfireEndProbability(end_prob);
    }
}

float CScriptGameObject::GetWeaponMisfireStart() const
{
    CWeapon* wpn = smart_cast<CWeapon*>(&object());
    return wpn ? wpn->GetMisfireStartProbability() : 0.0f;
}

float CScriptGameObject::GetWeaponMisfireEnd() const
{
    CWeapon* wpn = smart_cast<CWeapon*>(&object());
    return wpn ? wpn->GetMisfireEndProbability() : 0.0f;
}

void CScriptGameObject::SetWeaponBulletSpeed(float val)
{
    CWeapon* wpn = smart_cast<CWeapon*>(&object());
    if (wpn) wpn->script_set_bullet_speed(val);
}

float CScriptGameObject::GetWeaponBulletSpeed()
{
    CWeapon* wpn = smart_cast<CWeapon*>(&object());
    return wpn ? wpn->script_get_bullet_speed() : 0.0f;
}

void CScriptGameObject::AddWeaponMagSize(int delta)
{
    CWeapon* wpn = smart_cast<CWeapon*>(&object());
    if (wpn) wpn->script_add_mag_size(delta);
}

bool CScriptGameObject::HasUpgrade(pcstr upgrade) const
{""")

# 4. script_game_object_script3.cpp: registros Lua
edit('src/xrGame/script_game_object_script3.cpp',
"""		.def("weapon_in_grenade_mode", &CScriptGameObject::WeaponInGrenadeMode)""",
"""        .def("weapon_in_grenade_mode", &CScriptGameObject::WeaponInGrenadeMode)

        // Script API para mods: stats de arma en runtime (roguelike chips)
        .def("add_hit_power", &CScriptGameObject::AddHitPower)
        .def("get_hit_power", &CScriptGameObject::GetHitPower)
        .def("set_weapon_rpm", &CScriptGameObject::SetWeaponRPM)
        .def("get_weapon_rpm", &CScriptGameObject::GetWeaponRPM)
        .def("set_weapon_dispersion", &CScriptGameObject::SetWeaponDispersion)
        .def("get_weapon_dispersion", &CScriptGameObject::GetWeaponDispersion)
        .def("add_weapon_recoil", &CScriptGameObject::AddWeaponRecoil)
        .def("set_weapon_misfire", &CScriptGameObject::SetWeaponMisfire)
        .def("set_weapon_bullet_speed", &CScriptGameObject::SetWeaponBulletSpeed)
        .def("get_weapon_bullet_speed", &CScriptGameObject::GetWeaponBulletSpeed)
        .def("add_weapon_mag_size", &CScriptGameObject::AddWeaponMagSize)""")

print('\nParche aplicado completamente al repo de Anomaly.')
