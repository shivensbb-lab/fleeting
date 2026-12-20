# 07: How the safari guide sim runs

Shiv asked: *"how are you planning to run this: what resort, what cars, work out everything a safari guide sim
needs."* This is the master gameplay doc. It pulls the earlier GDD (`docs/mara-gdd/07-safari-guide-gameplay.md`) into
one plan and adds what was missing: the home camp, the vehicles, breakdowns, requests, tracking, the radio, the
calendar and the career. Numbers live in `mara/data/*.csv` so they can be tuned without code.

**Fiction rule:** the camp, the conservancy, the people and the vehicle models are **original**. The landscape,
rivers, animals, seasons and park rules are **real**. We don't name or copy a real camp or a real car brand unless we
get a licence.

---

## 1. The player

You're a young Kenyan guide starting at a small luxury tented camp on a private conservancy bordering the Maasai Mara
National Reserve. You start as a **spotter** in a senior guide's vehicle and finish, years later, as the camp's head
guide training others. The game is a life sim: work, skills, relationships, a home, days off. It's built around one
job done well.

## 2. Home: the camp

**Name: "Ridge Camp"** (Shiv kept it, 2026-12-20; check the final name isn't a real Mara camp before using it), on the
fictional **Olare Ridge Conservancy**. **It sits on the river** (Shiv): the east bank of the river through home
cell (5,2), about 150 m back from the water, at 35.1509 °E, 1.3170 °S, 1.6 km north of the reserve (doc 12 §5).
 It's modelled on the *type* of camp found in the real northern conservancies:

- **15 guest tents** (Shiv, 2026-12-20) on raised wooden decks along the riverbank: canvas walls, en-suite bucket or hot showers, a
  verandah facing the river.
- **Low-density conservancy rules** (one tent per ~700 acres is the real conservancy norm), which is why guiding here
  is different from the crowded reserve.
- **Solar power, a borehole and a staff of about 40**, mostly from the local Maasai community that owns the land.

Its place on the map: the conservancy sits on the **real terrain north-east of the reserve** (inside the 70 km
`mara_full` heightmap). We'll pick an 8 km second hero tile there with the terrain tool (§12). The camp layout itself
is fictional, so no real camp's site is reproduced.

### Facilities the guide actually uses

| Place | What you do there | System |
|---|---|---|
| **Guides' hut** (your bunk) | Sleep (saves the game), field journal, study for exams, check messages | Save, career, journal |
| **Briefing board & radio room** | Morning briefing: guest list, requests, overnight reports, weather, which areas are closed | Guests, radio, weather |
| **Workshop & fuel bunker** | Daily vehicle check, refuel (fuel is logged; the camp pays), fix faults | Vehicles §3 |
| **Mess tent & fire pit** | Meet guests, take requests, tell the day's stories at dinner (score boost if accurate) | Guests §4 |
| **Kitchen & store** | Load the cool box for bush breakfast/sundowner, first-aid kit, spare water | Kit |
| **Askari post** | Night escorts to tents; incidents (elephant in camp, lion calling, hippo on the lawn) | Night events |
| **Airstrip (shared)** | Pick up and drop off guests; emergency evacuations (flying-doctor call) | Guests, emergencies |
| **Waterhole hide** (unlockable) | Low-level photo hide; photographer guests love it | Upgrades |
| **Community** (consultant-designed) | Landowner meetings, the guide school, cultural visits done respectfully | Community goodwill |

Camp upgrades come from **Lodge Reputation** (more tents, a fly-camp kit, a hide, a spa tent; **no second vehicle**,
per Shiv's one-vehicle rule). The head guide (an NPC mentor) runs the camp's guiding side until you take that role.

**Ridge Camp is a full lodge you walk around on foot** (Shiv, 2026-12-20). Its layout, daily use, guests, staff,
build and stages are in **doc 14**. On foot it's first person; you can nap through midday in your room, and
spend your salary on things for that room (doc 14 §2, §3, §10).

## 3. Vehicles

All vehicles are original designs. The hero vehicle follows the **look of a classic long-wheelbase open safari 4x4**
(the 70-series Land Cruiser conversion that dominates East Africa) without copying any brand. Data is in
`mara/data/DT_Vehicles.csv`.

| Vehicle | Role | Notes |
|---|---|---|
| **Kifaru LX open safari 4x4** (hero) | Main game-drive vehicle | Open sides, canvas roof, 3 raised rows (6–7 guests), guide + spotter seats in front. Diesel, low-range box, diff lock. Rolled-up side canvas for rain. Fridge box, charging points, beanbags for cameras, rifle rack (ranger only) |
| **Pop-top 4x4 van** | Rival operators in the reserve; early-career borrowing | Roof hatch, 7 guests. Crowds crossings. Worse off-road. Shows the player what "budget safari" looks like |
| **Camp utility pickup** (NPC) | Supply runs, recovery, carrying the fly-camp kit | Driven by camp staff; comes to tow you if you're stuck |
| **Ranger patrol vehicle** (NPC) | Conservancy and reserve rangers | Enforces rules and responds to poaching or human–wildlife conflict events |

### How driving feels

- **Chaos Vehicle physics** tuned for low speed: 5–30 km/h most of the time, a heavy body, soft leaf-spring
  suspension. Stalling and low-range matter.
- **Surfaces** come from the landscape layers. Each has its own grip and roughness, and they change with rain:

  | Surface | Grip / handling |
  |---|---|
  | Murram (red gravel) roads | Good grip |
  | Black-cotton soil | Grips when dry; when wet it becomes ice-like mud that eats clutches. This is the classic Mara trap |
  | Sand luggas | Wheels dig in if you stop |
  | Long grass | Hides holes and rocks |
  | River fords | Depth versus wading depth matters |

- **Engine off at sightings** is a button and a habit. Idle noise raises disturbance; a cold restart spooks the
  closest animals a little.
- **Positioning** is the skill: sun behind the guests, the animal's path ahead of you, no blocking escape routes, and
  the right angle for the photographer in seat 3.

### Fuel

- **Tank:** 130 L.
- **Use:** about 14 L/100 km on game drives, about 1.2 L/h at idle, more in mud and low range.
- **Refuelling:** at the camp bunker only. Running dry means a radio call and a long, embarrassing wait.
- **Fuel log:** fuel is logged against your drives. The manager notices wasteful driving, which costs reputation.

### Breakdowns and recovery

Faults come from `mara/data/DT_VehicleFaults.csv`. Their chance rises with distance, rough ground, mud and skipped
maintenance:

| Fault | What happens | Field fix |
|---|---|---|
| Puncture | Common on acacia thorns and rocks | Get out to change the tyre: the full on-foot threat model applies, so check for lions first |
| Stuck in mud / sand | Wheels spin, the vehicle sinks | Diff lock, low range, sand mats, jacking and digging, or radio for the pickup's winch |
| Overheating | Dust and grass seeds block the radiator | Stop, clean the radiator, wait |
| Fuel-filter blockage | Dust | Swap the filter |
| Leaf-spring crack | Hard driving on rough ground | Limp home slowly |
| Flat battery | You left the fridge and charging on with the engine off | Jump start from another vehicle |
| Clutch failure | Mud abuse | Tow home |

The **daily check** at the workshop (tyres, fluids, radiator, filters, spare) is a short ritual minigame. Skipping it
saves 5 minutes and raises fault chances all day.

### Radio

- **VHF set in the vehicle** plus a handheld.
- **Channels:** the camp channel, the conservancy guides' channel, the reserve's shared channel, and an emergency
  channel.
- **Guides use code words** for animals (often Maa or Swahili nicknames) so guests and rival camps don't decode every
  sighting. This is a real habit. The game teaches you the codes, and learning them is part of being accepted.
- **Radio etiquette** feeds **Network Goodwill**:
  - share sightings,
  - don't flood them,
  - give way at a sighting when it's another vehicle's turn,
  - help a stuck vehicle.
- **Who talks, and when** (`DT_RadioLines.csv`, 39 lines, `radio_lines.py`): **rangers** on the reserve channel call
  in every park-rule breach (after 19:00, off-road, too close to a big cat, joining a full sighting, overstaying),
  speeding, crossings and fines; **other guides** share and ask for sightings (in code words), say when an animal has
  gone, queue politely at busy sightings, call crossings and ask for help when stuck; **Mama Njeri**, the head guide,
  gives the 18:30 "head out" warning, check-ins, breakdown and emergency calls; the **camp manager** sends side jobs,
  airstrip pickups, bush-breakfast timing, and hears about every fine. Every breach the drive subsystem reports
  (`ReportParkBreach`) makes a ranger say a line automatically (`UMaraRadioSubsystem::HandleParkBreach`) and costs a
  little network goodwill. Other triggers are called from gameplay with `SayLine(Trigger, Tokens, Roll)`; tokens are
  {Player}, {Species}, {Place}, {Minutes}, {Fine}, {Code}. A few lines are in Swahili with the English in the notes;
  **have a native speaker check them** before recording, as with the Maa in doc 08.

## 4. Guests

Guest types and their weights are in `mara/data/DT_GuestArchetypes.csv`. A stay is usually **3 nights (6–7 drives)**.
Each guest has a profile: wishlist, patience, fear, comfort, knowledge and photos (GDD 07 §7.7).
Who they are, what they ask for and the night incidents at the lodge: **doc 16** (guest stories).

### Requests

At dinner or the morning briefing, guests ask for things. Accepting is a promise: keeping it builds trust, breaking it
costs more than refusing would have.

| Request | Who asks | What it involves |
|---|---|---|
| "Can we see a leopard?" | Everyone | Plan around known territories, early starts, sausage-tree luggas; manage expectations honestly |
| "Photograph a crossing" | Photographer, VIP | A full-day reserve trip with a packed lunch; reading the herd; may not happen |
| "Bush breakfast" / "sundowner on a hill" | Honeymooners, families | Choose a safe, beautiful spot (sightlines, no buffalo in the thicket, the right light) |
| "No more bumpy roads" | Nervous guests, older guests | Route choice; comfort over coverage |
| "Can the kids track something?" | Family | A short guided walk to a safe track or dung trail, close to the vehicle |
| "Stay with the cheetah until she hunts" | Photographer | Patience versus other guests' boredom in the same vehicle |
| "Night drive" | VIP, birders | Conservancy only; red-filter spotlight; nocturnal species (GDD 03) |
| "We want to visit a village" | Some | Only through the community programme, done respectfully (consultant) |

**Mixed vehicles** are where the drama is: a photographer and a family with a bored 8-year-old in the same car. Seat
plans, explaining, and splitting the group between drives (other guests can go out with Mama Njeri) are the tools.

### What guests can't do

Stand up near predators, get out of the vehicle, feed animals, or shout at a sighting. You have to stop it, kindly.
Breaches cost Ethics and reputation even if the guest asked.

## 5. A game drive, start to finish

1. **Plan** (briefing board): weather, closures, overnight reports, radio rumours, guest wishes, fuel. Pick an area and
   a rough route.
2. **Search:** drive slowly and scan with binoculars. The spotter calls out finds. Signs come from tracks, alarm
   calls, vultures and herd behaviour (GDD 07 §7.4).
3. **Approach:**
   - slow down and come in from the side, on the animal's terms,
   - keep track of where the sun is,
   - in the reserve, stay on roads;
   - in the conservancy, go off-road within the rules (not over wet black-cotton soil, not near dens).
4. **At the sighting:**
   - engine off, position held;
   - **interpret**: tell them what they're seeing and why it matters, with the facts from the journal;
   - watch the animal's stress meter (diegetic signs: ears, tail, glances, moving off);
   - **give other vehicles their turn** (conservancy cap of 5).
5. **Leave well:** quietly, never cutting off a herd or a hunt.
6. **Small moments:** dung beetles, birds, plants and tracks fill the gaps and save patience.
7. **Break:** a coffee or breakfast stop at a safe spot.
8. **Home:** the fuel log, the vehicle check-in, and updating the journal (new individuals, territories).

Scoring per sighting:

> Value = species base × behaviour × light × proximity (within rules) × exclusivity, minus stress and crowding.

The prototype is `mara/sim/drive_sim.py` and the numbers are in doc 05 §5.

## 6. Tracking and the field journal

- **Signs:** footprints (species, age, direction, speed), dung (species, freshness), drag marks, feeding sign, scent
  marks, flattened grass, alarm-call direction.
- **Track age** depends on weather: crisp edges, insect tracks crossing it, dew, last night's rain or wind.
- **The track-reading minigame:** kneel (only when safe), compare to the journal's reference casts, then estimate age
  and direction. Accuracy grows with the **Tracking** skill and your Maasai tracker colleague's teaching.
- **The field journal** is your career's memory:
  - named individuals ("the Ridge Pride", "the old tusker with the broken left tusk") with ID photos (whisker spots,
    ear notches),
  - territories and favourite trees,
  - den sites, kill sites and crossing points.
- **Journal knowledge is the real currency:** a guide who knows the leopardess drinks at the lugga pool at 7am finds
  her. Nothing is magically marked on a map.

## 7. Rules: conservancy versus reserve

Reserve and conservancy rules are covered in GDD 07 §7.1 and the slice in doc 05 §1. In short:

| | Conservancy (home) | National Reserve (day trips) |
|---|---|---|
| Off-road driving | Yes, with rules | No |
| Vehicles per sighting | Capped at 5 | No cap (crowds) |
| Night drives and walks | Allowed | Not allowed |
| What it's like | Freedom and responsibility | The migration, crossings, crowds and rangers |
| Fees | Conservancy fees pay the landowners | Park entry fees |

**Enforcement:**
- **Rangers patrol both.** A breach seen by a ranger brings a warning, then a fine, then a suspension from the reserve.
- **Other guides report you too.**
- **Ethics** is a hidden score that colours everything: guest reviews, network goodwill, community goodwill, and the
  head guide's trust.

### The game's rules checked against the real reserve (2026-12-20)

| Rule | Real reserve | In the game | Status |
|---|---|---|---|
| Speed | 50 km/h on graded roads, 30 km/h on all other roads (management plan visitor code [7]; guides quote the same [1][2]; one site says 40 km/h everywhere [3]) | Road 50, Track **30** (was 40), conservancy off-road 25 (a game value), 5 km/h tolerance, 10 s grace (`vehicle_sim.py`) | Matches |
| Fine | Rangers can fine **KES 10,000 on the spot** [3]; the Mara Triangle's fines are on a 2019 chart image [5]. Guides quote up to KES 50,000 for off-road driving in the main reserve [6] | 10,000 KES per breach off the next salary (Shiv's rule) | Matches the on-the-spot fine. A bigger off-road fine is Shiv's call |
| Unpaid fines | Banned from the Mara Triangle for up to six months [5] | Warning, fine, then suspension from the reserve | Matches |
| Off-road | By zone [7]: High Use and Mara River Zone (1.5 km either side of the river) never; Low Use only to view lion, leopard or cheetah first seen from the road, then straight back | `park_rules.off_road_allowed` / `MaraParkRules.h`; every reserve area in `DT_Areas` has a `ReserveZone`. Conservancies keep their own rules | **In** |
| Hours | No entry after 18:30; out of the reserve, or back at your camp inside it, by 19:00; no night game drives [4][7] | `may_enter_reserve`, `after_curfew` (19:00–06:00 inside the reserve is a breach); night drives only in the conservancy | **In** |
| Busy sightings | 25 m from animals where possible (25 m minimum for big cats in the Low Use Zone); at most 5 vehicles round lion, rhino, leopard or cheetah, others wait 100 m back; move on after 15 min once someone is waiting [7]. The Mara Triangle uses 10 min [5] | `sighting_breach`: too close to a big cat, joining a full sighting (the game caps every sighting at 5, a little stricter than the plan), overstaying 15 min (10 in the Triangle) | **In** |

The drive subsystem exposes these to Blueprints (`MayEnterReserve`, `IsAfterCurfew`, `IsOffRoadAllowed`,
`CheckSighting`) and `ReportParkBreach` counts a breach against the drive and fires `OnParkBreach`, which the radio
uses for the ranger's call. The Python model and the C++ port are checked on 2,452 shared cases.

Still to do: the Mara Triangle chart for each fine, and the plan's rules at migration crossings (§ 5 of its visitor
code) once the crossings are on the map.

Sources (read 2026-12-20): [1] https://serengetimasaimara.com/self-drive-masai-mara/ ·
[2] https://masaimara.ke/masai-mara/ · [3] https://masaimara.ke/rules-and-regulations/ ·
[4] https://maasaimara.ke/entry-fees-rules/ · [5] https://www.maratriangle.org/visit/park-rules ·
[6] https://www.4x4kenya.com/masai-mara-park-fees-self-drive/ ·
[7] Maasai Mara National Reserve Management Plan 2023–2032, § 4.4 (zones) and the visitor code (p. 59)

## 8. Money and reputation

| Currency | Earned from | Spent on |
|---|---|---|
| **Salary** (monthly, the **only** money) | Your grade (§10) plus a yearly raise for good performance; fines are taken off it | Living costs, family back home (a life-sim thread), personal kit (binoculars, field guides, camera), savings |
| **Lodge Reputation** | Reviews, safety, sightings, ethics | Camp upgrades (the hide, more tents), more and better guests |
| **Network Goodwill** | Radio etiquette, helping others | Better and earlier radio information, help when stuck |
| **Community Goodwill** | Respecting rules, training local spotters, conservation work | New areas, landowner stories, access to the guide school |

**Shiv's rules:**
- **Money only comes as a salary.** Guests' stars and reviews don't pay you directly. They feed your performance
  rating, which decides your yearly raise and whether you can sit the next grade's exam. `TipUSD` in the scoring
  code is now only a "how generous was this guest" signal for reviews; it isn't paid to the player.
- **One vehicle.** You drive the same Kifaru LX for the whole game and look after it (daily check, repairs). There
  are no vehicle purchases or unlocks. Other vehicles are driven by NPCs.
- **New areas do unlock over time** (by grade, days worked and community goodwill; doc 12).
- **You have to sleep to end the day** (doc 12).

## 9. Time, day and night, and seasons

**A day:** the loop in GDD 07 §7.2. The morning drive is 06:15–09:45; the midday break covers the workshop, journal,
study and chatting with guests; the afternoon drive runs 16:00–18:30; then the sundowner, dinner, the night drive
(conservancy only) and askari escorts. **Shiv: a game hour lasts 10 real minutes** (the clock runs at 6× in every
activity; a project setting), and there is **no fast travel**. See doc 12 §3 for what that means for driving.

**The calendar** (weights in `mara/data/DT_Seasonality.csv`):

| Months | Season | What changes |
|---|---|---|
| Jan–Feb | Short dry | Green plains, resident game, good predators; the migration is calving in the southern Serengeti |
| Mar–May | **Long rains** | Black-cotton mud, closed tracks, swollen luggas, flash floods (GDD 02), few guests, cheap rates, newborns, dramatic skies |
| Jun–Jul | Dry, migration arrives | Herds pour in from the south; the first crossings; the season fills up |
| **Aug–Sep** | **Peak migration** | River crossings on the Mara (doc 05), lions and cheetahs feasting, crocodile ambushes, crowded crossings, full camp, demanding guests, high pressure |
| Oct–Nov | Short rains | Herds drift back south; quieter, green flush |
| Dec | Festive high season | Families, full camp, green landscape |

**The Great Migration:**
- herds are simulated as Mass flow fields (GDD 01 §1.3), moving north in June–July and south in October–November;
- crossings are emergent: a herd gathers, hesitates, and one animal commits;
- crossings can be **turned back by vehicles** that block the far bank.

## 10. Career

| Grade | How you get there | What it unlocks |
|---|---|---|
| **Spotter** | Start | Ride with the head guide; spot, learn the radio codes, carry the cool box. No guests of your own |
| **Junior guide** (Bronze-equivalent exam) | Pass the written + practical exam; good mentor reviews | Your own vehicle with easy guests, conservancy only |
| **Guide** (Silver-equivalent) | Exam + guest stars + no serious breaches | Reserve day trips, photographers, night drives, walking safaris |
| **Senior guide** (Gold-equivalent) | Exam + reputation + a specialism | VIP/private vehicles, fly-camp expeditions, research partnerships, training spotters |
| **Head guide** | Story arc: the mentor retires | Run the guide team, schedule vehicles and guests, decide camp policy |

The exams are a fictional guides' association modelled on how Kenyan guide certification works (a written test plus
a practical drive with an examiner). They are not branded as the real body unless we get permission.

**Skills** (they rise with use and study, as in a life sim): Spotting, Tracking, Driving, Interpretation, Birding,
Photography, Bushcraft, First Aid, Hospitality, Languages (Maa, Swahili, plus guests' languages for small bonuses).

**Life threads:**
- family in your home village (send money, visits on leave),
- friendships and rivalries with other guides,
- the mentor,
- a guide school for young community members.

## 11. Safety and emergencies

On-foot moments use the survival layer (GDD 05): changing a tyre, walking safaris, bush breakfasts and fly-camps.

Emergencies:
- guest heatstroke,
- a snakebite or bee-sting allergy,
- a vehicle stuck as night falls,
- an elephant mock-charging the vehicle,
- a flash flood at a lugga.

You handle them with first aid, the radio, and the evacuation flow (airstrip, flying doctor). Safety record is a big
part of Lodge Reputation, and a guest injury can end a season.

## 12. How it's built (Unreal, high level)

| System | Unreal | Data |
|---|---|---|
| Terrain, rivers | Landscape + Water plugin (`mara/terrain`, river import script) | Copernicus GLO-30 |
| Second hero tile (conservancy + camp) | Same terrain tool: `--slice-center <lon> <lat>` in the north-east | Picked once the camp area is decided |
| Vehicles | Chaos Vehicle; surface physical materials per landscape layer and wetness | `DT_Vehicles`, `DT_VehicleFaults` |
| Animals | StateTree individuals + Mass herds (GDD 01) | `DT_Fauna`, `DT_Seasonality`, `DT_SightingBehaviour` |
| Guests | Guest subsystem; satisfaction maths ported from `drive_sim.py` | `DT_GuestArchetypes` |
| Radio, guides | AI rival guides as Mass-lite agents with schedules; radio message bus | Codes table (to write) |
| Time, weather | Sky rig + climate subsystem (GDD 02/03) | `DT_Seasonality` |
| Journal, career | SaveGame + data assets per individual animal | Generated per save |
| Rendering | Lumen HWRT, VSM, DLSS (doc 06) | `DefaultEngine.ini` |

## 13. First playable slice

Doc 05 is **"Crossing Day"**: one reserve morning drive in August on the real Mara–Talek tile. It tests sightings,
positioning, rules, guests and the crossing. Camp and career come after it:

1. **Slice 1, Crossing Day** (doc 05): drive, sightings, guests, crossing, scoring.
2. **Slice 2, a day at camp:** briefing board, workshop check, one conservancy drive with off-road rules, a
   puncture, a sundowner, dinner stories, the askari walk. It builds the core of the walkable lodge (doc 14 §9).
3. **Slice 3, a guest's stay:** 3 nights, requests, mixed guests, reviews and a performance rating.
4. Then the calendar, the career and the life threads.

**After the first mission the game is an open world** (Shiv's call): from day 2 the whole ~70 km map is free
to drive, and slices 2–3 become the open world's daily loop. See doc 11.
