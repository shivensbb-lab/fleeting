# 14: Ridge Camp, the full lodge

**Shiv's call (2026-12-20): "Add a full lodge."** Ridge Camp is no longer just where drives start and end. It's a
proper luxury tented lodge you walk around on foot, with guests, staff and wildlife living in it around the clock.

Ground rules, unchanged:
- **Made-up lodge.** "Ridge Camp" and "Olare Ridge Conservancy" are working names: check them against real Mara camps
  before release. No real lodge's name, layout or architecture is copied. It's built on the *type* of camp found in
  the northern conservancies (doc 07 §2).
- **No fast travel,** inside the lodge or out. **Sleep ends the day** (and saves). **10 real minutes per game hour.**
  The midday nap (§3) skips time, not distance: you still walk to your room.
- **Salary is the only money you have.** You can spend it on things for your own room (§2). The lodge's upgrades
  are paid for by the lodge, unlocked by its reputation.
- **First person on foot** (Shiv, 2026-12-20). The camera stays first person everywhere you walk.
- **One vehicle.** The lodge's utility pickup and the ranger car are NPC vehicles, never yours.

## 1. Where it sits

- **Site:** the east bank of the river through home cell (5,2), about 150 m back from the water, in the conservancy
  1.6 km north of the reserve boundary (setting `CampGridLocalCm`, doc 12 §5). Moved there on 2026-12-20 (Shiv:
  "Move the camp"): the first spot was 9 km inside the national reserve, where night drives aren't allowed.
- **Unfenced,** like real conservancy camps. Animals walk through, which is half the magic and most of the night
  events.
- **The shared airstrip** is a short drive away. Guests arrive by light aircraft, and you drive to collect them.

## 2. Layout

The lodge has **15 guest tents** (Shiv, 2026-12-20) and is laid out along the riverbank, roughly 650 m end to end. Guests live on the river side, staff on the
landward side, joined by raised boardwalks and sand paths lit with low lanterns.

Concept blockouts of this layout (from the air, the deck and the boardwalk at night): doc 17.

```
                         (plains, track to the airstrip and the conservancy)
   STAFF VILLAGE ── solar farm ── borehole & water tower
        |                                                  
   workshop & fuel bunker ── vehicle shade ── store ── laundry
        |                    |
   guides' quarters      kitchen ── staff mess        askari post
   (your room)               |                          |
 ------------------- back-of-house fence line (a low hedge, not a wall) ----------
   Tents 1-6      ARRIVAL BOMA ── MAIN AREA (lounge, bar, library, dining deck)    Tents 7-12  Family   Honeymoon
   (boardwalk)    car park          |            |            |                    (boardwalk) tents    tent 15
                                fire pit (boma)  pool deck    spa tent (upgrade)                13-14    (far end)
                                    |
                          river viewing deck ── waterhole hide (upgrade, upstream)
  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ the river (hippos) ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
                                   (the reserve, across the water)
```

### Guest side

| Space | What's there | Used for |
|---|---|---|
| **Arrival boma** | Thatched shade, car park, welcome drinks table, hand-wash basins | Guest arrivals and departures, loading up for drives |
| **Main area** | Open-sided thatch-and-canvas lounge, bar, library/map room with a sightings board, dining deck over the river | Meals, briefings with guests, taking requests, evening drinks |
| **Fire pit (boma)** | Circle of chairs round a fire, facing the river | Dinner stories (doc 07 §4), sundowners in camp on wet days |
| **Pool deck** | Small plunge pool, loungers, river view | Guests' midday downtime |
| **River viewing deck** | Benches, a mounted spotting scope | Watching hippos and crocs, quick guest chats |
| **Guest tents 1–12** | Canvas tents on raised wooden decks: bed, en-suite bucket shower, verandah facing the river | Guests' own space; you only visit by invitation or for an incident |
| **Family tents 13–14** | Two linked tents sharing a deck | Families (doc 07 guest archetypes) |
| **Honeymoon tent (15)** | At the far, quietest end, with an outdoor bath | Honeymooners; the longest night walk |
| **Spa tent** (upgrade) | Two treatment beds | Guest happiness on long stays |
| **Waterhole hide** (upgrade) | Low sunken hide at a waterhole upstream | Photographer guests (already in doc 07 §2) |

### Staff side (back of house)

| Space | What's there | Used for |
|---|---|---|
| **Guides' quarters: your room** | A small staff tent or banda with a bed, desk, locker, and photos from your own drives on the wall. **Things you buy with your salary** go here (see below) | **Sleep (ends the day, saves)**, **midday nap** (§3), field journal, exam study, messages from home |
| **Radio room & office** | Briefing board, radio base set, conservancy map, guest folders | Morning briefing, booking board, overnight reports, closed areas (doc 07 §2) |
| **Workshop & fuel bunker** | Inspection pit, tools, spare tyres, logged fuel pump | Daily vehicle check, refuelling, repairs (doc 07 §3) |
| **Kitchen & store** | Cool boxes, the first-aid kit, water | Loading bush breakfasts and sundowners |
| **Staff mess** | Long table, tea urn, TV for football | Staff relationships, gossip that becomes radio tips |
| **Askari post** | Fire, torch, radio | Night escorts, incident reports |
| **Laundry, solar farm, borehole, water tower** | Working lodge kit | Set dressing and the odd fault event ("the pump's down": no hot showers, guests grumble) |
| **Staff village** | Housing for the ~40 staff, mostly from the local Maasai community | Community goodwill visits, done respectfully (doc 07 §2) |

**Your room, bought with your salary** (Shiv: "u can spend ur salary"). Ordered through the camp manager and brought
in on the supply plane a few days later, so there's no shop to walk to. Prices are in `DT_RoomItems.csv` and balanced
against the pay in `DT_Career.csv` (tests in `test_room_items.py`):

- **Where the pay goes:** fines come off first, then living costs (3,000 KES a month: the lodge gives you food and a
  bed), then the share you send home to your family (25% by default, your choice). The rest is yours.
- **What that leaves:** a spotter keeps about 16,500 KES a month, a junior guide about 27,800.
- **The balance:** a spotter can buy a few small things in the first month; nothing costs more than about 8 months of
  a spotter's savings; the camera is the big goal (about 7 months as a spotter, 4 as a junior guide); the whole list
  takes about a year as a junior guide. One 10,000 KES fine wipes out most of a spotter's month.

| Item | Price (KES) | Arrives in | What it does |
|---|---|---|---|
| Prints of your own photos | 1,500 | 3 days | Look only |
| Potted plants | 800 | 3 days | Look only |
| Woven rug | 3,000 | 4 days | Look only |
| Solar reading lamp | 2,500 | 4 days | Look only |
| Canvas camp chair | 6,000 | 5 days | Look only |
| East African mammal field guide | 3,500 | 4 days | Study 5% faster |
| East African bird field guide | 4,500 | 4 days | Study 5% faster |
| Guide exam study pack | 6,000 | 5 days | Study 10% faster |
| Wind-up radio | 4,000 | 4 days | Comfort and look |
| Music player and speaker | 9,000 | 5 days | Comfort and look |
| Thicker mattress | 12,000 | 6 days | Sleep recovers 5% more |
| Your own 10x42 binoculars | 35,000 | 7 days | Spot 5% further |
| Camera with a zoom lens | 120,000 | 10 days | Photos 10% sharper |
| Long telephoto lens | 90,000 | 10 days | Photos 10% sharper (needs the camera) |

The room only changes how it looks and these small perks. It never buys a second vehicle or skips any travel.

## 3. What you do there, through the day

| Game time | On foot at the lodge |
|---|---|
| **05:30** | **Every day starts here (Shiv, 2026-12-20): you wake at dawn in your room** (first light is about 06:10, sunrise about 06:30 all year this close to the equator). Never in the vehicle at the gate. Walk to the radio room for the briefing board: guests, requests, weather, closed areas |
| **05:45** | Workshop: vehicle check, fuel, load the cool box at the kitchen |
| **06:00** | Collect your guests at the arrival boma and drive out |
| **10:30** | Back for brunch on the dining deck: talk to your guests and log the morning in the journal |
| **11:00–15:30** | **Free midday, fully playable on foot:** repairs, study, staff mess, the viewing deck, guest chats that turn into requests, side jobs (a vervet monkey in the bar, a snake near tent 3). **Or take a nap:** walk to your room, lie down, and wake at 15:15 for tea. The nap doesn't end the day or save, and anything urgent (a radio call, an incident) wakes you |
| **15:30** | Tea at the main area, then the afternoon drive |
| **19:00** | Fire pit and dinner: tell the day's stories (more accurate means a better score) |
| **21:30–22:30** | Walk guests to their tents with the askari: incidents happen here (an elephant at the honeymoon tent, a hippo on the path, lions calling) |
| **Any time** | **Sleep in your room** to end the day. If you're still out driving, the day goes on |

At higher grades the lodge adds:
- **walking safaris** that start on foot from the arrival boma (Guide grade);
- **fly-camp** nights out on the conservancy;
- **teaching new spotters** (head guide).

## 4. How guests use it

Guests are full characters with their own day. When you aren't with them, they keep doing things:

| Guests do | Where | Why it matters |
|---|---|---|
| Arrive and depart (by plane) | Airstrip, then the arrival boma | You drive the airstrip run; first impressions count toward their rating |
| Eat (3 meals, tea, drinks) | Dining deck, fire pit | Where you hear what they want and what went wrong |
| Rest, swim, read | Their tent, pool, library | Shows who is tired, bored or ill (heat, bad sleep) |
| Watch the river | Viewing deck | They spot things and ask you about them; a right answer raises satisfaction |
| Spa, gift table | Spa tent (upgrade) | Small satisfaction boosts on long stays |
| Night walk with you and the askari | Boardwalks | Thrills or frights: a hippo at a safe distance is a highlight; a close call is a complaint |

Their reviews at the end of a stay count the lodge as well as the drives. Lodge Reputation (doc 07 §8) unlocks the
upgrades in §6.

## 5. The people who live there

All fictional:
- **Camp manager:** runs the lodge, hands out side jobs.
- **Head guide:** your mentor until you take the role.
- **Spotter:** your partner on drives.
- **Chef and barman:** meals, the cool box, lodge gossip.
- **Askari:** night escorts, incident calls.
- **Mechanic:** helps in the workshop, comes with the pickup for recoveries.
- **Housekeeping, gardeners, the radio operator.**

They have daily routines, remember how you treat them, and feed the life-sim threads (doc 07 §10).

## 6. Upgrades (Lodge Reputation; the lodge pays, not you)

- **More tents:** none needed. The lodge starts at 15 (Shiv, 2026-12-20). Going bigger is Shiv's call.
- **Spa tent.**
- **Waterhole hide.**
- **Fly-camp kit.**
- **Better workshop tools:** faster repairs.
- **A solar and battery upgrade:** fewer power faults.

**No second vehicle** (Shiv: one vehicle). This replaces the "second vehicle" upgrade doc 07 §2 used to list.

## 7. How it's built in Unreal

| Part | How |
|---|---|
| **Level** | A Level Instance `LI_RidgeCamp` on the home tile, streamed by World Partition like the rest of the map. Tents and open-sided buildings, so **no loading screens and no interiors to stream**, just canvas walls |
| **Walking** | **First person.** The same on-foot character that changes tyres and does walking safaris, with a full body you can see (legs, hands, shadow; in ray-traced reflections too). Get in and out of the vehicle at the arrival boma and the workshop |
| **Nap** | An interaction on your bed, 11:00–15:00 only (`TakeMiddayNap()`): fade out, run the simulation forward to 15:15 (guests, staff, animals keep their schedules), fade in. Interrupted by radio calls or incidents. Not a save |
| **People** | Staff and guests as characters with **StateTree** schedules using **Smart Objects** (a bar stool, a pool lounger, the workshop pit). Up to ~75 people (about 30 guests in 15 tents, about 40 staff, a few visitors), LODed; off-screen people stay as schedule data only |
| **Wildlife in camp** | The same animal actors and territories (doc 12 §6). Camp "visitor" spawns at night (elephant, hippo, bushbuck) and by day (vervets, baboons, hornbills) |
| **Light at night** | Lanterns and path lights, with only a few shadow-casting lights. **Hardware ray tracing** gives the canvas and thatch their soft night look. Check the cost on Shiv's PC (the `game-visuals` rule: same view, time and seed before and after) |
| **Save** | Sleeping in your room is the nightly save (doc 11 §6). Guest and staff state, upgrades, the calendar and the things you've bought for your room go into it |
| **Data** | Spaces, schedules, upgrades and room items in data tables (`DT_LodgeSpaces`, `DT_LodgeSchedules`, `DT_LodgeUpgrades`, `DT_RoomItems`), added with tests when slice 2 starts |

## 8. Assets (free route)

| Asset | Source |
|---|---|
| Tents, decks, boardwalks, thatched (makuti) roofs, the main area | **Built by code in Blender** (doc 13 §0), from real dimensions. Canvas, timber and thatch materials from Poly Haven / Megascans (free) |
| Furniture and clutter (beds, chairs, lanterns, crates, cool boxes, tools) | Megascans and Poly Haven props; simple pieces built in Blender |
| People | **MetaHuman** (free for Unreal projects; check its licence on day one), dressed in plain fictional uniforms with no real lodge's logo |
| Sound | Night sounds (hippos, lions, crickets), kitchen, generator hum: free CC0 libraries, credited |

## 9. Where it fits in the build

| Stage | Lodge work |
|---|---|
| **Slice 1: Crossing Day** (doc 05) | None: it starts on the road |
| **Slice 2: a day at camp** (doc 07 §13) | The **core lodge**: your room, radio room, workshop, kitchen, arrival boma, main area, fire pit, two guest tents, the askari path. Walking on foot, staff schedules, one night incident |
| **OW-1** (doc 11 §7) | Lodge placed on the real terrain on the river; drive between it and Crossing Day |
| **OW-2: the daily loop** | **The full lodge:** all 15 tents, pool, viewing deck, staff mess, back of house, guest schedules, airstrip arrivals, night events |
| **OW-5: career** | Upgrades (tents, spa, hide, fly-camp), head-guide duties, teaching spotters |

## 10. Decided (Shiv, 2026-12-20)

1. **Camera on foot: first person.**
2. **Midday: both.** The 45 real minutes stay fully playable, and you can nap in your room to skip to the afternoon
   (it doesn't end the day or save).
3. **Your room: yes,** you can spend your salary on things for it (§2).
4. **Size: 15 guest tents** from the start (tents 1–12, family tents 13–14, honeymoon tent 15).
5. **Name: Ridge Camp** stays (still check it isn't a real Mara camp's name before release).
6. **Day start: wake at dawn in your room** (05:30), not in the vehicle at the gate.
