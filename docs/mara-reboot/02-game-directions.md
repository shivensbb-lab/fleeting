# 02 — Game Directions (Fresh Start)

> **Update 2026-12-19:** Shiv chose a different direction: a **safari-guide life simulator in a 1:1 replica of the Mara**. See [03-mara-replica-assets.md](./03-mara-replica-assets.md). The pitches below are kept for reference; Dusk Line's light-pressure and Wind Map's scent ideas carry over into the on-foot moments (walking safaris, breakdowns).

**Brief:** start over. The core is **getting home across the Mara** past lions, cheetahs and other dangers. Everything below is new; none of it carries over from `docs/mara-gdd/`.

---

## Direction A — **Dusk Line**

| | |
|---|---|
| **Hook** | *The sun is your health bar.* Your motorbike dies 18 km from home at 3 pm. Every minute the light drops, the Mara changes hands, from grazers to hunters. Get home before full dark, or survive the night out there. |
| **Player fantasy** | Outthink the bush. No weapons that win fights: just knowledge, nerve and route choices, with each choice a bet against the clock. |
| **Core loop** | **Read** (sun angle, wind, birds, herds) → **Choose** the next leg of the route (fast and exposed vs slow and covered) → **Cross** it (move, freeze, detour, wait out a threat) → **Recover** (shade, water, breath) → light drops → repeat with higher stakes. |
| **What makes it tick** | One visible, always-moving resource (daylight) that everything else trades against: every detour, wait or rest costs light, and losing light makes every predator bolder. |
| **Vertical slice (20–25 min)** | The last 6 km, starting at golden hour: cross a dry lugga where a cheetah mother is hunting; skirt a lion pride waking up; a river crossing at the one shallow point as the light goes red; a final run to the boma lights as hyenas start calling. |

## Direction B — **The Herd Comes Too**

| | |
|---|---|
| **Hook** | *You're not getting home alone.* You're bringing back a small herd of your family's goats after a grazing trip went wrong. They're slow, loud, they panic, and every predator in the valley knows they're there. |
| **Player fantasy** | The protector. You keep a group of creatures that can't save themselves alive through calm, positioning and hard choices. |
| **Core loop** | **Move** the herd (lead, push, whistle, a herding dog companion) → **Sense** threats closing in → **Decide**: stand and deter, divert the herd, split it, or let one animal go to save the rest → **Regroup** and count heads. |
| **What makes it tick** | The herd is inventory, noise source and bait all at once. Losses are permanent and are counted at the gate when you get home. |
| **Vertical slice (20–30 min)** | Drive the herd across a croc-watched river, hold a thorn-fenced night stop against a hyena probe, then cross the open plain at dawn while a cheetah picks off stragglers. |

## Direction C — **Wind Map**

| | |
|---|---|
| **Hook** | *The wind is the level designer.* Every valley is a living puzzle: wind direction carries your scent, and it shifts on a rhythm you can learn. Path so that what you smell like never reaches what wants to eat you. |
| **Player fantasy** | The ghost. Cross ground full of predators without one of them ever knowing you were there. |
| **Core loop** | **Observe** wind tells (grass lean, dust, smoke, a dropped pinch of soil) → **Plan** a path through the scent field → **Move** in the gusts, hold in the lulls → **Adapt** when the wind swings mid-crossing. |
| **What makes it tick** | A readable scent plume (shown only through the world, never a HUD arrow) turns open savannah into stealth geometry that changes over time. |
| **Vertical slice (15–20 min)** | One valley with a resting lion pride, a cheetah on a termite mound, and a buffalo herd in between. Two scripted wind shifts force a route change halfway across. |

---

## Recommendation: **Dusk Line**, with Wind Map's scent system inside it

- **Dusk Line has the strongest hook**, and it explains itself in one sentence and one screenshot: a figure on a golden plain, a sun touching the horizon, and a long way still to go.
- **It's built on the Mara's strongest asset, its light.** The changing day is the difficulty curve, so the landscape itself tells the player how much danger they're in.
- **Wind Map's system slots in as Dusk Line's stealth layer**, so we keep its best idea without making a pure puzzle game.
- **The Herd Comes Too is the best sequel or DLC idea**, but escorting AI is expensive to build well and risky for a first slice.

---

## One-Page Design: **DUSK LINE**

**Logline.** Eighteen kilometres, one sunset, and a landscape that belongs to the hunters after dark.

**Player.** *Saning'o* (placeholder name, to be confirmed with Maasai consultants), 19, a conservancy vet-clinic assistant riding home from a call-out when the bike's engine seizes. He grew up here: he knows the land, but he's never had to cross it on foot at dusk.

**Pillars.**
1. **Light is life.** Daylight is the main resource, and everything costs it.
2. **Read, don't fight.** Avoid danger by reading signs; fighting is a desperate, usually losing last move.
3. **Every animal is honest.** Predators and herds behave as real animals do, with clear tells the player can learn.

**The three meters.**
| Meter | Shown by | Drains / fills |
|-------|----------|----------------|
| **Light** | The sky itself, plus a small sun-disc on the compass rim | Falls in real time; can't be refilled |
| **Breath** | Breathing audio, a narrowing view | Sprinting and fear drain it; resting in cover fills it |
| **Thirst** | Dry-mouth audio, heat shimmer stronger in the view | The heat drains it; water sources (risky ones too) fill it |

**Danger escalation (driven by sun elevation).**
| Phase | Sun | Who's active | Player feel |
|-------|-----|--------------|-------------|
| Afternoon | > 25° | Cheetahs hunting, elephants at water, buffalo in thickets | Tense but readable |
| Golden hour | 25° → 5° | Lions waking, hyenas leaving dens | Every shadow could be something |
| Last light | 5° → 0° | Lions hunting, crocs active at crossings | Commit to a route now |
| Dark | < 0° | Everything with eyeshine | Survival mode: fire, high ground, wait for dawn (fail-forward, not game over) |

**Player verbs.** Walk, run, crouch, freeze, climb (rocks, low trees), throw (stone or stick, as a distraction), stand tall (deter), drop a pinch of soil (read wind), drink, light a fire (only once it's dark).

**Threat tells (examples).**
- **Cheetah:** sits on a mound scanning → low walk → sprint. It doesn't hunt people, but crossing its hunt line spoils its kill, and a mother with cubs will bluff-charge.
- **Lions:** ears and heads come up → one stands → they spread out. Freeze and back away slowly; never run.
- **Elephant:** ears out, head shake (warning) vs ears pinned and silent (real charge).
- **Birds:** a guineafowl alarm or giraffes all staring the same way means something's in the grass there.

**Win / lose.** Win: reach the family boma; the time and light left set the ending's tone. Fail: being caught by a predator restarts from the last landmark you reached (cairns or termite mounds act as checkpoints). Getting caught by darkness isn't failure: the night section is harder, but you can play through it.

**Vertical slice: "The Last Six Kilometres" (20–25 minutes).**
1. **Lugga (5 min):** a dry, sandy riverbed. A cheetah is stalking gazelles on the far bank; cross behind its hunt or wait for it to finish. Teaches freezing and reading wind.
2. **Kopje (5 min):** a boulder outcrop for a vantage point and water in rock pools. Hyrax alarms reveal a resting leopard. Teaches climbing and alarm calls.
3. **Pride flats (7 min):** open grassland where a lion pride is waking at golden hour. The wind shifts halfway across. Teaches standing tall vs freezing.
4. **River (5 min):** one shallow crossing at last light, with croc eyes on the surface and hippos grunting upstream. Timing and nerve.
5. **The run home (3 min):** the boma fire is visible on the ridge, hyenas are calling behind you, and the final sprint is limited by Breath.

**Build order (Unreal).**
1. Sky and sun-driven time of day with a fast-forward debug key.
2. Player movement with Breath and Thirst.
3. One wind field with visible tells (grass, dust).
4. A lion StateTree (rest → alert → stalk → charge) reading light level and scent.
5. Graybox the five beats, then playtest.
6. Add cheetah, hyena and croc behaviour; then art and audio.

**Out of scope for the slice.** Crafting, inventory beyond a water bottle, weapons, open-world streaming, multiple seasons.

**Cultural note.** The protagonist, his family and home must be written and voiced with paid Maasai consultants. Nothing here is final until they've reviewed it.
