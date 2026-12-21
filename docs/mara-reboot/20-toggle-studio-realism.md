# 20. Toggle Studio methods applied to the Mara (Dec 21, 2026)

Shiv connected ToggleOps on Dec 21 and asked to use its free skills to improve the Mara game. ToggleOps planned the job and picked the free Toggle Studio pack (free for a limited time). 12 of its skills fit the Mara and were read in full. The rest of its plan were off-topic picks (a Roblox game kit, a desk-ergonomics audit, a sleep plan, outreach emails, PowerPoint visuals, a dropshipping ad pipeline) and were left out. No paid step, image or video generation, or Pro skill was used.

This doc adds to doc 19 (tutorial steps + realism loop). Where they overlap, doc 19's 8.5/10 critic bar stays and this doc adds the measured checks and caps around it. All methods below are rewritten for an open-grass savanna and 36 animals; the original packs were built for forests, seas, sci-fi and cars.

## 1. Studio loop (skill 00): how every Mara build day runs
- Keep a `studio/` folder in the repo: BRIEF, BARS, SHOTS, ROUNDS (one ledger line per round), QUALITY (every quality setting and the round it was set), RESEARCH (what was learned when a flaw would not die), DIRECTOR_NOTES (Shiv's words, verbatim, newest last; read first every round and outrank critics).
- A fresh session continues from those files alone. Never re-ask or rebuild what works.
- **Prove the hardest part first.** Before scattering 40 km² of grass, make one preview still at final look of the riskiest shot and time it. For the Mara that is: an adult elephant at 8-15 m in red oat grass at midday, with the vehicle bonnet in the foreground. If that still cannot reach the reference, stop and say so then.
- **Rounds.** Each round names one new method (not the same attempt with tweaks), builds one shot to exceptional before widening, renders stills from fixed camera presets, scores with fresh critics, logs numbers.
- **Two-try rule.** A flaw gets at most two tries with the same method. If try two is not clearly better, it becomes research: how pro artists build that thing, written in RESEARCH.md, then rebuilt their way.
- **Quality never goes down to save time.** Samples, shadow resolution, fog range, volume steps, Nanite density: diff QUALITY.md every round; a lower value is reverted. Slow frames mean fewer stills, not a cheaper look.
- **Budget before launch.** At most 2-3 parallel helpers, a 10-minute cap per preview frame on Shiv's RTX 5070 Ti, stop at a set share of the usage window.
- **Slop ban.** No glowing orbs, popping rings, decorative particles, lens flares without a sun in frame, on-screen text in showcase shots, purple accents. Removing one is half the job: fill the gap with real light, dust, scale or detail.

## 2. Art direction (skill 01): what makes it read as the Mara and not "a savanna"
- **Mara-only list** (the reference search and the idea test): red oat grass gold in the dry season, green after the short rains; black-cotton soil patches and red murram tracks; Balanites and umbrella acacia (Vachellia tortilis) silhouettes; whistling thorn with galls; granite kopjes; the Mara River's brown water, steep banks and crocodiles; Oloololo escarpment on the west horizon; Musiara and Paradise plains; wildebeest columns in the migration (Jul-Oct); dust devils; Maasai red shuka as the one strong accent; olive-green safari vehicles with pop-up roofs; ranger signposts and stone cairns.
- **Colour roles** as named constants in the scene code: ground (grass gold, soil red-brown, dust) and sky hold 70-90% of the frame; the hero (animal) most of the rest; one accent under 5% in one place per shot (a shuka, a lit lamp at camp, a sunset rim). An accent in many places means nothing.
- **Avoid the default look.** A builder always reaches for golden hour + one warm key + slow orbit. Deal the look: list 3 candidate looks that fit the Mara (hard midday heat haze, pre-storm slate sky with lit grass, blue-hour dust after a herd passes), render the hardest shot in each, Shiv picks. His pick or praised look always wins over critics.
- **Shot list** (`studio/SHOTS.md`): one row per showcase shot with a fixed camera preset in code (lens, height, move), the reference it answers to, what must move, what to watch. Low and wide (17-28 mm) close to big animals; scale from foreground grass and the vehicle, not from telephoto squeeze. Each wide has at least 3 depth layers fading into haze and one object of known size near the camera.
- **Tells checklist** before any still goes anywhere: flat pale areas, grey and washed out vs reference, clipped/crushed, perfect edges, uniform surfaces, floating objects (hooves without contact shadow), no scale, product-shot framing (animal dead centre at eye level), frozen world, visible repetition in instanced grass and trees.

## 3. Environment, air and light (skills 04, 08, 09)
- **Kopjes:** build rock like rock, never noise on a sphere: fractured block, voxel remesh, layered displace (crackle, squashed strata, fine), planar decimate into facets, several fused blocks per kopje in odd numbers, one hero stack, smaller satellites close by, each sunk 15-40% into the soil. Script: `mara_kopje_rocks.py` (tested in Blender 4.5, 7.7k polys per kopje, 3.7 s Cycles preview on CPU).
- **Materials in layers, each named so it can be switched off to find a problem:** base colour from 2-3 tones by a large noise; speckle (mid noise remapped ~0.85-1.12) multiplied in; cavity from AO; two-stage bump (large shapes, then fine grain chained in, fine much weaker); micro detail faded out by camera distance so close-ups gain pores and wides do not shimmer; roughness from noise, never one number. One noise per job: colour, roughness and bump each get their own scale.
- **Animal hides:** `mara_hide_detail.py` adds that layer stack on top of a TRELLIS/Hunyuan3D baked texture, with presets for elephant, rhino, buffalo, hippo, croc and short coats, plus Mara red dust on the lower body and back (elephants dust-bathe). Tested on spheres in Blender 4.5. Two Blender 4.5 traps it guards against: the Bump node's Distance defaults to 0.001 (bumps invisible unless set in metres) and the Mix node's "A"/"B" names find the float sockets, not the colour ones.
- **Light rig:** one warm hero sun that alone carries the dust scatter; bounce for fill (never a raised flat ambient); a rim only the hero animal sees for separation in showcase shots; every non-hero light has volume contribution 0 (the biggest render cost measured).
- **Air:** one fog volume fitted to the set, denser low (exponential height fog), with slowly drifting noise; a thin ground skin of dust; far layers lighter, lower contrast, bluer (Oloololo escarpment should read blue-grey). Mist must glow, not darken: measure the horizon band before and after any fog change; it must get brighter and softer, never darker. Sun shafts only from the real sun through real occluders (acacia canopies, dust from a herd), never painted cards.
- **River:** the ocean recipe is wrong for the Mara River (brown, slow, silty). Keep its ideas: water roughness low (~0.05) but normals from three chained ripple scales drifting at their own rates (multi-scale ripples make the glitter, roughness alone smears), foam broken by noise and gathered at rocks and crocs, a wet dark glossy band on banks and rocks at the waterline, far water faded into haze.
- **Sky:** never empty. A sky that is flat and pale over a big share of the frame is tell #1; bake a procedural cloud sky once to a 16-bit EXR and drive its strength from one `WorldGain` value per shot.
- **Look:** AgX in Blender (watch warm sunset colours turning salmon), one restrained bloom with a high threshold, exposure set per shot so clipped and crushed are each under 0.5% unless the sun is in frame.

## 4. Unreal (skills 15, 20): build there, verify there
- Stay in Unreal for the game. Only make in Blender what Unreal cannot (animal meshes, rigs, mocap bakes), then export in and look at it in Unreal next to the Blender render before using it.
- Connect Unreal so Claude can run and look: Python Editor Script Plugin + Remote Execution on (loopback only), or the Unreal MCP; probe with a read-only actor count before touching anything.
- **Every session:** run `ue_mara_session_init.py` (written, not yet run; first run on Shiv's PC). It sets lights to Movable (no "Preview" stamps), VSM on, shadow quality 3, Lumen GI and reflections at final gather 3, sky light real-time capture of the Sky Atmosphere, manual exposure (no pumping when a herd fills the frame), dust-coloured height fog with volumetric fog on, re-applies the cvars that reset on restart, and saves the level. Every value is set explicitly each run because remote Python keeps stale values.
- `Config/DefaultEngine.ini`: `[SystemSettings] r.Nanite.Foliage=True`, restart before capturing. Grass blades and acacia leaves: Nanite "Preserve Area" so thin geometry is not stripped bare.
- **Skeletal foliage and animals have no Lumen distance fields:** if a wind-animated acacia is a skeletal mesh, add an invisible static trunk proxy (not rendered in main or depth pass, no shadow) so Lumen does not leak sky light through it. No canopy proxies (they darken the scene several stops).
- Hidden shadow-casting trees (hidden in game, cast hidden shadow) can break up a hot unwanted sun patch on the track without blocking the camera.
- **Material rules:** save look upgrades under versioned names (`/Game/Look/v3/...`); a deleted or moved material silently turns meshes into the grey grid with no Python error. Roughness/ORM maps: compression TC_MASKS, sRGB off (a wrong setting silently fails the compile). Call `modify()` on components before edits and save explicitly.
- **Kifaru LX vehicle:** paint is satin/dusty, not showroom: clear coat only where it is really glossy, coat roughness 0.08-0.14 (never under 0.03 on a low-poly body), red Mara dust up the lower panels, matte plastics and canvas without coat so they do not reflect white sky streaks; tinted glass with darker glancing edges by Fresnel; tyres with roughness variation and dust; real contact shadows on all four wheels (VSM on, no floating gap).
- Dirt tracks: dry red murram base, roughness 0.55-0.9; never under ~0.25 or low sun blows highlights white.
- **Verify in the engine every round:** play in editor, read the output log for "Failed to compile" and script errors, capture frames, compare to the reference shot by shot. Motion is judged from a recording or a frame strip, never two stills. Always test the packaged EXE (doc 19).
- **Cutscenes** (arrival at camp, a lion hunt the player witnesses): a Level Sequence per scene; first shot is an establishing two-shot with the vehicle and the animal in one frame; keep the predator's silhouette clear and on one screen side; get one approved still of the key frame before adding dust, shake or effects; any hit-stop timed in seconds (0.04-0.15 s) and restored in real time; camera smoothing by exponential damping, hard cut after a teleport.

## 5. Critic panel (skill 07): how doc 19's 8.5 bar is judged
- Critics are fresh helpers with only the images and the bar: no code, no history, never told who made it. The builder's own score is logged and never decides (measured self-scores ran ~14 points high).
- Lenses: art director (side by side with a real Mara photo), realism forensics (render and real photo unlabeled, random order: which is CG and why), detail (full-size crops near, mid, far and the flattest tiles), motion (frame strips with the camera frozen). 2 critics per lens per milestone, 3 for anything Shiv sees; if two differ by more than 1.0 on 10, add one.
- **Caps that override scores:** a flat unvaried area at full size caps materials and far detail at 7/10; realism forensics sure it is CG (over 70%) means that shot fails the realism pass and caps light and materials at 7.5; a placeholder or untextured stand-in caps near detail at 6; a frozen world (grass, dust, animals still with the camera still) caps motion at 5.
- Steadier than scores: count passes of "would a stranger take this for a photograph at normal viewing size?" per shot across rounds. A change counts only if it holds two rounds. When scores plateau, two more rounds with different methods, then freeze and write the honest remaining tells.
- Calibration: one critic also scores a real Mara photo blind; if it scores under 9, the critics are harsh and the gap is added back. If renders beat the real photo, the panel is inflated: raise the bar.
- `mara_look_stats.py` gives the measured part: clipped and crushed share, flat-pale share per tile, the ground/sky/hero/accent shares against the 70-90% and under-5% bars, and per band (sky, horizon, ground) brightness, saturation and sharpness against a real photo (sharpness ratio outside 0.6-1.67 is a finding). Tested on a Blender preview: it flagged the empty sky correctly.

## 6. Animals: model, rig, check, mocap, retarget (skills 10-13, the creature-mocap pack)
Free path end to end, sized for Shiv's RTX 5070 Ti (16 GB):
1. **Concept image** per species only if no good reference photo exists: full body, A-pose-like stance, legs apart, mouth closed, plain grey background, three-quarter view (image-to-3D copies what it sees). Shiv's own photos or free field-guide references first; no paid image generation.
2. **Mesh:** TRELLIS (Shiv's pick, MIT; runs locally at 16 GB) or Hunyuan3D-2.1 as the second try. Hunyuan3D's licence excludes the EU, UK and South Korea, so it is fine in the UAE.
3. **Auto-rig:** UniRig (MIT, needs 8 GB, fits). 3 candidate rigs per species. Shared skeletons per body plan (Shiv OK'd) still get checked per species.
4. **Rig check, best of 3:** `mara_rig_check.py` scores every hoof/paw on the ground has a bone, left and right legs match, joints sit inside the body, no broken bones, 95%+ of the skin weighted. Take a rig at 90+; a rig breaking a core rule scores under 50 and is re-rigged once, then fixed by hand (Symmetrize for a bad side). Tested in Blender 4.5: an intact quadruped scored 100; one with a missing leg and one with a 40% longer leg both scored 41 and were rejected. Not yet tested on real UniRig output.
5. **Move video:** a short clip of the animal's move with a locked camera, whole body in frame, feet visible. Free route: Kling's free allotment in its own app (watermarked, 5 s). It is the one step that may run out of free credits; any paid top-up waits for Shiv's yes with the price.
6. **Mocap:** quadrupeds need MoCapAnything V2 (MIT code and weights) on the video plus the picked rig's skeleton, giving motion on that exact skeleton. RGB MoCap is for human-shaped bodies only, and its model weights and SMPL-X are non-commercial, so it is not used for Mara animals. Alternative that needs no video: Shiv's behaviour sheets (doc 15) drive hand-keyed cycles in code for walk/trot/graze, with mocap only for showcase moves.
7. **Bake and preview:** bake the BVH onto the rig, then a 5 s 720p EEVEE preview next to the source clip. Checks: no limb through the body, hooves planted without sliding, nothing flips between frames.
8. **Fur:** Toggle Studio has no fur method. Short coats get the hide detail layer as a base under Blender hair curves; lion manes and long fur are a separate research job (two-try rule applies).

## 7. Sound (skill 06)
- Every sound has a visible cause; one palette (one recording family for hooves, one for vehicle, one bird set), never a different room per sound.
- Distance: what is far is quieter, duller and wetter; one distance rule for every layer; near sounds mono and centred. Huge things (elephant rumble, herd) sound slow, low and heavy.
- Ambience bed first (wind in grass, insects, distant birds by time of day), effects 3-10 dB over it, about 5 effects per 10 s in cutscenes; variation by 4+ takes cycled, not random pitch.
- Levels for trailers and cutscenes: -14 LUFS integrated, true peak at or under -1 dBTP after encoding, the loudest moment 30-60% in, the end quieter with a tail to silence; at least half the hard cuts land on a sound.
- Licensed or self-made audio only, every file credited. Claude cannot hear: every claim about a sound comes with a measurement, and a person listens once.

## 8. What waits for Shiv's PC (Dec 22 onward)
- Run `ue_mara_session_init.py` on the Mara level and read its report; add the DefaultEngine.ini line and restart.
- Set up `studio/` and prove the hardest still (elephant at 8-15 m, midday, bonnet in frame) before scattering the full map.
- Run TRELLIS, UniRig and `mara_rig_check.py` on the first species; MoCapAnything V2 install from its README.
- Kopje and hide-detail scripts on real terrain and real animal meshes, tuned by render against real Mara photos.
- Critic rounds against real photos with `mara_look_stats.py`.

## Scripts (Blender ones in `mara/tools/blender/toggle_studio/`, the Unreal one in `unreal/Scripts/`)
| Script | Runs in | Tested |
|---|---|---|
| `mara_rig_check.py` | Blender 4.5 background | yes, on built test rigs |
| `mara_kopje_rocks.py` | Blender 4.5 | yes, Cycles preview |
| `mara_hide_detail.py` | Blender 4.5 | yes, Cycles preview on spheres |
| `mara_look_stats.py` | Python 3 + numpy + Pillow | yes, on a preview still |
| `ue_mara_session_init.py` | Unreal Editor Python | compiles only; first run on the PC |

Credit: methods from Toggle Studio by ToggleOps (free for a limited time), rewritten for the Mara; no ToggleOps file is copied whole.

Test renders: `media/20-kopje-test-render.png` (one kopje, 3.7 s Cycles CPU preview, blockout look), `media/20-hide-detail-test.png` (elephant preset folds on a test sphere under raking sun).
