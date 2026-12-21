"""ue_mara_session_init.py - run once per Unreal Editor launch on the Mara level (UE 5.x, Python Editor Script Plugin).

  In the editor: Tools > Execute Python Script, or remote:  python ue_run.py ue_mara_session_init.py
Sets EVERY value explicitly each run (remote Python keeps stale values between scripts).
Not run yet: written in the cloud on Dec 21; first real run is on Shiv's PC. Read the printed
report: any 'SKIPPED' line is a setting that did not apply and means a lower-quality look.

What it does (Toggle Studio Unreal realism rules, adapted from a forest to open savanna):
  - sun, sky light, fill lights -> Movable (no 'Preview' stamps, no baked-light dependency)
  - Virtual Shadow Maps on, shadow quality 3, Lumen GI + reflections, final gather quality 3
  - sky light: real-time capture of the Sky Atmosphere (open savanna has no HDRI ground to hide)
  - exposure: Manual, EV ~13 for the Mara's hard midday sun (forest overcast was EV 11); tune per shot
  - Exponential Height Fog: thin dry-season dust haze, warm inscatter, low falloff so far hills go blue-grey
  - cvars: Nanite foliage on (also put r.Nanite.Foliage=True in Config/DefaultEngine.ini and restart)
Material/asset rules it cannot do for you are in doc 20 section 4.
"""
import unreal

REPORT = []
def setp(obj, prop, val, label=None):
    try:
        obj.set_editor_property(prop, val); REPORT.append(f"ok      {label or prop} = {val}")
    except Exception as e:
        REPORT.append(f"SKIPPED {label or prop}: {e}")

LOOK = {  # one place for the look; per-shot overrides go in the shot table, never by editing here mid-round
    "sun_lux": 100000.0, "sun_pitch": -52.0, "sun_yaw": 205.0, "sun_temp": 5600.0,
    "sky_intensity": 1.0, "ev100": 13.0, "white_temp": 6500.0,
    "fog_density": 0.012, "fog_falloff": 0.12, "fog_inscatter": unreal.LinearColor(0.82, 0.70, 0.55, 1.0),
    "fog_start": 300.0,
}

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = eas.get_all_level_actors()

def of(cls): return [a for a in actors if isinstance(a, cls)]

# 1. Lights movable, sun angle and colour
for a in of(unreal.DirectionalLight):
    c = a.get_component_by_class(unreal.DirectionalLightComponent)
    c.modify()
    setp(c, "mobility", unreal.ComponentMobility.MOVABLE, "sun mobility")
    setp(c, "intensity", LOOK["sun_lux"], "sun lux")
    setp(c, "use_temperature", True); setp(c, "temperature", LOOK["sun_temp"])
    setp(c, "atmosphere_sun_light", True)
    setp(c, "cast_shadows", True)
    a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=LOOK["sun_pitch"], yaw=LOOK["sun_yaw"]), False)
for cls, comp in ((unreal.PointLight, unreal.PointLightComponent), (unreal.SpotLight, unreal.SpotLightComponent),
                  (unreal.RectLight, unreal.RectLightComponent)):
    for a in of(cls):
        c = a.get_component_by_class(comp); c.modify()
        setp(c, "mobility", unreal.ComponentMobility.MOVABLE, f"{a.get_actor_label()} mobility")
for a in of(unreal.SkyLight):
    c = a.get_component_by_class(unreal.SkyLightComponent); c.modify()
    setp(c, "mobility", unreal.ComponentMobility.MOVABLE, "skylight mobility")
    setp(c, "real_time_capture", True, "skylight real-time capture of Sky Atmosphere")
    setp(c, "intensity", LOOK["sky_intensity"], "skylight intensity")
    try: c.recapture_sky(); REPORT.append("ok      skylight recaptured")
    except Exception as e: REPORT.append(f"SKIPPED recapture: {e}")
if not of(unreal.SkyAtmosphere):
    REPORT.append("MISSING Sky Atmosphere actor: add one (Place Actors > Visual Effects) for a real savanna sky")

# 2. Height fog = dry-season dust and distance haze
fogs = of(unreal.ExponentialHeightFog)
if not fogs:
    fogs = [eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))]
    REPORT.append("ok      spawned ExponentialHeightFog")
for a in fogs:
    c = a.get_component_by_class(unreal.ExponentialHeightFogComponent); c.modify()
    setp(c, "fog_density", LOOK["fog_density"]); setp(c, "fog_height_falloff", LOOK["fog_falloff"])
    setp(c, "fog_inscattering_luminance", LOOK["fog_inscatter"], "fog inscatter (warm dust)")
    setp(c, "start_distance", LOOK["fog_start"])
    setp(c, "enable_volumetric_fog", True, "volumetric fog (sun shafts through dust)")

# 3. Post process: manual exposure, Lumen quality, no auto-exposure pumping when a herd fills the frame
ppvs = of(unreal.PostProcessVolume)
if not ppvs:
    ppvs = [eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))]
    REPORT.append("ok      spawned PostProcessVolume")
for p in ppvs:
    p.modify()
    setp(p, "unbound", True, "PPV infinite extent")
    s = p.get_editor_property("settings")
    for prop, val in (("override_auto_exposure_method", True), ("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
                      ("override_auto_exposure_apply_physical_camera_exposure", True),
                      ("auto_exposure_apply_physical_camera_exposure", False),
                      ("override_auto_exposure_bias", True), ("auto_exposure_bias", 0.0),
                      ("override_white_temp", True), ("white_temp", LOOK["white_temp"]),
                      ("override_lumen_final_gather_quality", True), ("lumen_final_gather_quality", 3.0),
                      ("override_lumen_scene_lighting_quality", True), ("lumen_scene_lighting_quality", 3.0),
                      ("override_dynamic_global_illumination_method", True),
                      ("dynamic_global_illumination_method", unreal.DynamicGlobalIlluminationMethod.LUMEN),
                      ("override_reflection_method", True), ("reflection_method", unreal.ReflectionMethod.LUMEN)):
        setp(s, prop, val, f"PPV {prop}")
    p.set_editor_property("settings", s)
REPORT.append(f"note    manual exposure: set the camera's EV100 ~{LOOK['ev100']} for midday, ~11 golden hour, ~8 dusk")

# 4. Engine settings that reset on restart
for cmd in ("r.Shadow.Virtual.Enable 1", "sg.ShadowQuality 3", "r.Nanite.Foliage 1",
            "r.Lumen.DiffuseIndirect.Allow 1", "r.VolumetricFog 1"):
    unreal.SystemLibrary.execute_console_command(None, cmd); REPORT.append(f"ok      {cmd}")

# 5. Save explicitly (edits made from Python vanish on reopen otherwise)
try:
    unreal.EditorLevelLibrary.save_current_level(); REPORT.append("ok      level saved")
except Exception as e:
    REPORT.append(f"SKIPPED save: {e}")

print("\n".join(["MARA SESSION INIT"] + REPORT))
