# 15: Animal behaviour sheets

<!-- Written by mara/sim/behaviour_sheets.py from mara/data/DT_SpeciesBehaviour.csv, DT_AnimClipSets.csv and DT_Fauna.csv. Edit the tables, then run the script; test_all.sh fails if this file is stale. -->

How each of the 36 species moves, reacts to the vehicle and to people on foot, feeds and hunts, and which animation clips it needs. These sheets are what the animators, the herd code (`MaraHerd.h`) and the MoCapAnything clip list (doc 13 §15) work from.

- **Numbers** are adult (male where the sexes differ), rounded, and **checked against published adult ranges** (2026-12-20, table below; `test_species_ranges.py` fails if one drifts outside). The game reads them from `DT_SpeciesBehaviour`, so a fix is one cell.
- **Distances** come from `DT_Fauna` (doc 07 §4): the alert distance for a vehicle, the closest the park rules let you go, and the alert distance on foot. Closer than the alert distance, the animal does its reaction below. The reaction is per species; the herd code (`MaraHerd.h`) adds the real-world build-up: a stare first, then the reaction if you keep coming.
- **Clips:** each skeleton family has a base set (shared, retargeted); each species adds its own signature clips. Every species still has its own model (Shiv's rule).

## Reactions

| Reaction | What the animal does |
|---|---|
| Ignore | carries on as if you weren't there |
| Watch | stops, faces you and watches |
| MoveOff | walks away at its own pace |
| Flee | runs away |
| MockCharge | warns (stare, ears out, head shake), then bluff-charges and stops short if you keep coming |
| Charge | warns first, then charges for real if you keep coming or surprise it close |

## At a glance

| Species | Skeleton | Walk / top speed (km/h) | Vehicle | On foot | Diet | Hunts by |
|---|---|---|---|---|---|---|
| Lion | big cat | 5 / 74 | Ignore | Charge | Carnivore | Stalk |
| Leopard | big cat | 4 / 58 | Watch | Charge | Carnivore | Stalk |
| Cheetah | big cat | 5 / 101 | Watch | MoveOff | Carnivore | Sprint |
| Spotted hyena | dog type | 5 / 59 | Watch | MockCharge | Scavenger | Chase |
| Nile crocodile | crocodile | 1 / 13 | Flee | Charge | Carnivore | WaterAmbush |
| African wild dog | dog type | 5 / 65 | Watch | MoveOff | Carnivore | Chase |
| African bush elephant | elephant | 6 / 24 | Watch | MockCharge | Mixed | None |
| Eastern black rhino | rhino | 5 / 54 | Flee | Charge | Browser | None |
| Common hippopotamus | hippo | 3 / 29 | MoveOff | Charge | Grazer | None |
| Masai giraffe | giraffe | 5 / 58 | Watch | MoveOff | Browser | None |
| Cape buffalo | buffalo | 5 / 58 | Watch | Charge | Grazer | None |
| Western white-bearded wildebeest | horse type | 6 / 79 | MoveOff | Flee | Grazer | None |
| Plains zebra | horse type | 5 / 65 | MoveOff | Flee | Grazer | None |
| Topi | horse type | 5 / 68 | Watch | Flee | Grazer | None |
| Common eland | horse type | 5 / 40 | Flee | Flee | Browser | None |
| Coke's hartebeest | horse type | 5 / 68 | Watch | Flee | Grazer | None |
| Defassa waterbuck | antelope | 4 / 47 | Watch | Flee | Grazer | None |
| Impala | antelope | 5 / 58 | Watch | Flee | Mixed | None |
| Thomson's gazelle | antelope | 5 / 72 | Watch | Flee | Grazer | None |
| Grant's gazelle | antelope | 5 / 68 | Watch | Flee | Mixed | None |
| Common warthog | warthog | 4 / 47 | MoveOff | Flee | Grazer | None |
| Kirk's dik-dik | antelope | 4 / 41 | Flee | Flee | Browser | None |
| Klipspringer | antelope | 4 / 40 | Watch | Flee | Browser | None |
| Black-backed jackal | dog type | 6 / 54 | Ignore | MoveOff | Omnivore | Pounce |
| Bat-eared fox | dog type | 4 / 47 | Watch | Flee | Insectivore | Dig |
| Serval | big cat | 4 / 50 | Watch | MoveOff | Carnivore | Pounce |
| Caracal | big cat | 4 / 58 | Flee | Flee | Carnivore | Pounce |
| Honey badger | honey badger | 4 / 25 | Ignore | Charge | Omnivore | Dig |
| Olive baboon | primate | 4 / 43 | Ignore | MockCharge | Omnivore | Forage |
| Vervet monkey | primate | 4 / 40 | Ignore | MoveOff | Omnivore | Forage |
| Martial eagle | flier | 0 / 54 | Watch | Flee | Carnivore | StrikeFromAir |
| Secretarybird | ground bird | 3 / 29 | MoveOff | MoveOff | Carnivore | StompStrike |
| Kori bustard | ground bird | 3 / 22 | MoveOff | MoveOff | Omnivore | Forage |
| Grey crowned crane | ground bird | 3 / 22 | Watch | MoveOff | Omnivore | Forage |
| Southern ground hornbill | ground bird | 3 / 25 | Ignore | MoveOff | Carnivore | Forage |
| Lilac-breasted roller | flier | 0 / 43 | Ignore | MoveOff | Insectivore | PerchDrop |

## Checked against published ranges

Game value, then the published adult range (both sexes). Top speed: the game's sprint (flight for perching birds) and the fastest reported. Sources: **W** = the species' English Wikipedia article (read 2026-12-20); **WILSON** = Wilson et al. 2013, Nature 498:185; Sharp 1997, J. Zool. 241:493; **HUTCH** = Hutchinson et al. 2003, Nature 422:493; **FG** = a figure the article doesn't state (mostly top speeds); a common field-guide value, to confirm in a printed guide.

| Species | Height m | Length m | Mass kg | Top km/h | Sources |
|---|---|---|---|---|---|
| Lion | 1.2 (1–1.25) | 2.0 (1.6–2.08) | 190 (118–225) | 74 (max 74) | W, FG |
| Leopard | 0.65 (0.45–0.8) | 1.6 (0.9–1.9) | 60 (24–90) | 58 (max 59) | W, FG |
| Cheetah | 0.8 (0.67–0.94) | 1.25 (1.1–1.5) | 50 (21–65) | 101 (max 104) | W, WILSON |
| Spotted hyena | 0.8 (0.7–0.915) | 1.4 (0.95–1.66) | 60 (44–86) | 59 (max 60) | W |
| Nile crocodile | 0.5 (0.3–0.6) | 4.5 (3.5–5) | 400 (225–750) | 13 (max 14) | W, FG |
| African wild dog | 0.7 (0.6–0.75) | 1.0 (0.71–1.12) | 25 (18–36) | 65 (max 66) | W |
| African bush elephant | 3.2 (2.47–3.36) | 6.0 (4.5–7.5) | 6000 (2600–6900) | 24 (max 24) | W, HUTCH, FG |
| Eastern black rhino | 1.6 (1.32–1.8) | 3.3 (2.8–3.75) | 1100 (800–1400) | 54 (max 55) | W |
| Common hippopotamus | 1.5 (1.3–1.65) | 3.4 (3.3–3.45) | 1500 (1300–1500) | 29 (max 30) | W |
| Masai giraffe | 3.3 (2.5–3.7) | 4.7 (3.8–4.7) | 1200 (828–1300) | 58 (max 64) | W, FG |
| Cape buffalo | 1.5 (1.4–1.6) | 3.0 (2.1–3) | 700 (500–900) | 58 (max 60) | W |
| Western white-bearded wildebeest | 1.3 (1.15–1.45) | 2.2 (1.7–2.4) | 220 (140–290) | 79 (max 80) | W |
| Plains zebra | 1.35 (1.27–1.4) | 2.3 (2.17–2.46) | 300 (175–322) | 65 (max 70) | W |
| Topi | 1.2 (1.04–1.26) | 2.0 (1.5–2.1) | 120 (90–160) | 68 (max 70) | FG |
| Common eland | 1.6 (1.25–1.83) | 3.0 (2–3.45) | 600 (300–942) | 40 (max 40) | W |
| Coke's hartebeest | 1.25 (1–1.5) | 2.0 (2–2.5) | 150 (100–200) | 68 (max 80) | W, FG |
| Defassa waterbuck | 1.25 (1.19–1.27) | 2.1 (1.77–2.35) | 230 (161–262) | 47 (max 54) | W, FG |
| Impala | 0.85 (0.7–0.92) | 1.3 (1.2–1.6) | 55 (40–76) | 58 (max 90) | W, FG |
| Thomson's gazelle | 0.65 (0.6–0.7) | 1.0 (0.8–1.2) | 22 (15–35) | 72 (max 80) | W, FG |
| Grant's gazelle | 0.85 (0.75–0.95) | 1.4 (1.4–1.66) | 60 (35–80) | 68 (max 79) | W, FG |
| Common warthog | 0.7 (0.635–0.85) | 1.3 (0.9–1.5) | 75 (45–150) | 47 (max 48) | W |
| Kirk's dik-dik | 0.38 (0.35–0.45) | 0.65 (0.55–0.72) | 5 (3.8–7.2) | 41 (max 42) | W, FG |
| Klipspringer | 0.55 (0.43–0.6) | 0.9 (0.75–1.15) | 12 (8–18) | 40 (max 47) | W, FG |
| Black-backed jackal | 0.45 (0.38–0.48) | 0.8 (0.67–0.81) | 9 (6–13) | 54 (max 60) | W, FG |
| Bat-eared fox | 0.35 (0.3–0.4) | 0.55 (0.46–0.66) | 4 (3–5.3) | 47 (max 50) | W, FG |
| Serval | 0.55 (0.54–0.62) | 0.8 (0.67–1) | 12 (8–18) | 50 (max 79) | W, FG |
| Caracal | 0.45 (0.4–0.5) | 0.9 (0.71–1.08) | 15 (7–19) | 58 (max 79) | W, FG |
| Honey badger | 0.28 (0.23–0.28) | 0.75 (0.55–0.77) | 10 (5–16) | 25 (max 30) | W, FG |
| Olive baboon | 0.7 (0.55–0.7) | 0.8 (0.5–1.14) | 24 (10–37) | 43 (max 43) | W, FG |
| Vervet monkey | 0.3 (0.25–0.35) | 0.5 (0.3–0.6) | 5 (3.4–8) | 40 (max 43) | W, FG |
| Martial eagle | 0.8 (0.78–0.96) | 0.8 (0.78–0.96) | 4.5 (2.2–6.5) | 54 (max 72) | W, FG |
| Secretarybird | 1.3 (1.2–1.37) | 1.3 (1.1–1.5) | 4 (3.74–4.27) | 29 (max 32) | W, FG |
| Kori bustard | 1.2 (0.71–1.5) | 1.2 (0.9–1.35) | 12 (4.8–18) | 22 (max 25) | W, FG |
| Grey crowned crane | 1.0 (0.9–1.1) | 1.0 (1–1.12) | 3.5 (3–4) | 22 (max 25) | W, FG |
| Southern ground hornbill | 1.0 (0.9–1.29) | 1.0 (0.9–1.29) | 4 (2.2–6.2) | 25 (max 29) | W, FG |
| Lilac-breasted roller | 0.25 (0.2–0.3) | 0.37 (0.36–0.38) | 0.1 (0.087–0.11) | 43 (max 54) | W, FG |

## Clip sets per skeleton family

Base clips first, in the order to make them. Footage is what to feed MoCapAnything (doc 13 §15): Shiv's own video, CC0/CC-BY, or licensed, never YouTube rips. Families are listed by how many species share them, so the first rows unlock the most animals.

| Family | Species | Base clips | Footage for MoCap |
|---|---|---|---|
| antelope | 6 | Idle, Alert, Walk, Trot, Gallop, TurnL, TurnR, Graze, Browse, Drink, LieDown, LieIdle, StandUp, Bolt, Struggle, Dead | Impala or gazelle video, side view, including leaps |
| big cat | 5 | Idle, Sit, LieSternal, LieSide, Sleep, Yawn, Groom, Walk, Trot, Gallop, Stalk, Crouch, Pounce, Grapple, Feed, Drink, Snarl, TurnL, TurnR | Lion walking and lying video; cheetah sprint footage separately |
| horse type | 5 | Idle, IdleLook, Walk, Trot, Canter, Gallop, TurnL, TurnR, Graze, GrazeStep, Drink, LieDown, LieIdle, StandUp, Alert, Bolt, Kick, Roll, Struggle, Dead | Wildlife video of zebra or wildebeest from the side, walking and galloping |
| dog type | 4 | Idle, Sit, Lie, Walk, Trot, Lope, Gallop, Sniff, Feed, Drink, Snap, TurnL, TurnR | Hyena or wild dog trotting, side view |
| ground bird | 4 | Idle, Walk, Run, Peck, Preen, Alert, TakeOff, Flap, Glide, Land | Crane or bustard walking, side view, and take-off |
| flier | 2 | Perch, Preen, LookAround, TakeOff, Flap, Glide, Soar, Land | Eagle or roller take-off and landing; soaring can be procedural |
| primate | 2 | Idle, Sit, Walk, Run, Climb, Forage, Groom, Threat, TurnL, TurnR | Baboon walking on all fours and sitting; hands need clean views |
| buffalo | 1 | Idle, Walk, Trot, Gallop, TurnL, TurnR, Graze, Alert, LieDown, StandUp, Charge | Buffalo herd walking and stampede |
| crocodile | 1 | Idle, Bask, BellyCrawl, HighWalk, Gallop, Swim, Submerge, Lunge, Feed | Crocodile high-walk and slide-in footage |
| elephant | 1 | Idle, Walk, FastWalk, TurnL, TurnR, Graze, Browse, Drink, Alert, LieDown, StandUp | Elephant walking side view, drinking, ears and trunk visible |
| giraffe | 1 | Idle, Pace, Gallop, TurnL, TurnR, Browse, Alert, LieDown, StandUp | Giraffe pacing and galloping side view |
| hippo | 1 | Idle, Walk, Run, Graze, Swim, Alert, LieDown, StandUp | Hippo walking on land at dusk; underwater walk can be procedural |
| honey badger | 1 | Idle, Walk, Trot, Run, TurnL, TurnR, Sniff | Honey badger trotting and digging |
| rhino | 1 | Idle, Walk, Trot, Gallop, TurnL, TurnR, Browse, Alert, Wallow, LieDown, StandUp, Charge | Black rhino trotting and turning |
| warthog | 1 | Idle, Walk, Trot, Run, TurnL, TurnR, Alert, LieDown, StandUp | Warthog trotting with tail up |

That's 607 clips across all species, but only 284 to make, because base sets are shared and retargeted.

## Species

### Lion (*Panthera leo*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| big cat (shared skeleton) | 1.2 m tall, 2.0 m long, 190 kg | walk 5, trot 13, run 43, top 74 km/h | pride, 1–20 | nocturnal (peaks 5-9, 16-20) |

- **Moves:** Heavy, rolling walk with the head low; trots rarely; gallops only in short bursts of under 200 m. Gaits: Walk, Trot, Gallop.
- **Vehicle** (alert inside 5 m, never closer than 20 m): carries on as if you weren't there. **On foot** (alert at 80 m): warns first, then charges for real if you keep coming or surprise it close. Treats a quiet vehicle as part of the landscape. On foot it growls, flicks the tail and can charge, males especially near a kill.
- **Feeds and hunts:** Females stalk in a loose fan using cover, then a short rush; several lionesses pull down wildebeest, zebra and buffalo. Males take over the kill. Also scavenges from hyenas.
- **For the animator:** Most of the day is spent lying flat or on the side (the most-seen clip). Panting in heat; tail tip twitches constantly. Males: mane should move with the body, not on its own.
- **Clips:** the big cat set (19 clips) plus its own: Roar, Mount, CubCarry, DragKill.

### Leopard (*Panthera pardus pardus*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| big cat (shared skeleton) | 0.65 m tall, 1.6 m long, 60 kg | walk 4, trot 11, run 36, top 58 km/h | solitary, 1–3 | nocturnal (peaks 5-8, 17-20) |

- **Moves:** Low, smooth walk that hugs cover; climbs trunks fast with the forelegs wrapped round, comes down head first. Gaits: Walk, Trot, Gallop, Climb.
- **Vehicle** (alert inside 25 m, never closer than 25 m): stops, faces you and watches. **On foot** (alert at 100 m): warns first, then charges for real if you keep coming or surprise it close. Freezes and watches a vehicle, then slips away if pushed. On foot, if cornered or wounded it attacks; otherwise it is gone before you see it.
- **Feeds and hunts:** Stalks to within a few metres, then pounces; impala, gazelle, warthog, baboon. Hauls the carcass into a tree to keep it from lions and hyenas.
- **For the animator:** The tree pose (draped over a branch, legs hanging) needs its own clips. Tail hangs and swings slowly. Movement is quieter and lower than a lion's.
- **Clips:** the big cat set (19 clips) plus its own: Climb, TreeRest, HaulKill, Descend.

### Cheetah (*Acinonyx jubatus*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| big cat (shared skeleton) | 0.8 m tall, 1.25 m long, 50 kg | walk 5, trot 14, run 50, top 101 km/h | coalition, 1–5 | diurnal (peaks 6-10, 15-18) |

- **Moves:** Long-legged, light walk; the sprint is a rotary gallop with a flexing spine and the tail used as a rudder; runs out of breath after 20–30 s. Gaits: Walk, Trot, Gallop.
- **Vehicle** (alert inside 15 m, never closer than 30 m): stops, faces you and watches. **On foot** (alert at 150 m): walks away at its own pace. Watches vehicles calmly and may use them as a lookout. On foot it backs off; it is the least dangerous big cat to people.
- **Feeds and hunts:** Hunts by day: walks in plain view, stalks a little, then a sprint of a few hundred metres; trips gazelle and impala with a forepaw slap, then a throat hold. Loses many kills to lions and hyenas.
- **For the animator:** Needs a dedicated high-speed sprint (do not just speed up the gallop) and a long panting recovery after the chase. Males often move as a coalition of 2–3 brothers.
- **Clips:** the big cat set (19 clips) plus its own: Sprint, TripKill, MoundLookout, ChirpCall.

### Spotted hyena (*Crocuta crocuta*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| dog type (shared skeleton) | 0.8 m tall, 1.4 m long, 60 kg | walk 5, trot 11, run 36, top 59 km/h | clan, 1–30 | nocturnal (peaks 5-8, 17-20) |

- **Moves:** Sloping back, rocking walk; an easy lope that it can keep up for kilometres. Gaits: Walk, Lope, Gallop.
- **Vehicle** (alert inside 10 m, never closer than 15 m): stops, faces you and watches. **On foot** (alert at 60 m): warns (stare, ears out, head shake), then bluff-charges and stops short if you keep coming. Inquisitive around vehicles, even chewing tyres at night. On foot it is bold in a group and will rush in, but usually backs off a person who stands tall.
- **Feeds and hunts:** Hunts as well as scavenges: runs down wildebeest and zebra over long distances in groups; mobs lions off kills. Bones are crunched, nothing left.
- **For the animator:** Females are larger and lead. Wallowing in mud in the heat is a common sight. Whoop calls at night are a key sound cue tied to a head-up clip.
- **Clips:** the dog type set (13 clips) plus its own: Whoop, Giggle, DenEmerge, Wallow.

### Nile crocodile (*Crocodylus niloticus*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| crocodile (own skeleton) | 0.5 m tall, 4.5 m long, 400 kg | walk 1, trot 4, run 9, top 13 km/h | aggregation, 1–40 | cathemeral (peaks 10-16) |

- **Moves:** Belly crawl or a high walk on land, both slow; small crocodiles can gallop briefly. In water it moves with the tail, legs pressed to the body. Gaits: BellyCrawl, HighWalk, Gallop, Swim.
- **Vehicle** (alert inside 10 m, never closer than 15 m): runs away. **On foot** (alert at 30 m): warns first, then charges for real if you keep coming or surprise it close. Slides into the water if a vehicle comes close. On foot near the water's edge it lunges explosively; this is the river's main danger to people.
- **Feeds and hunts:** Waits submerged at crossing points, lunges at wildebeest and zebra, drags them under and spins (death roll) to tear pieces off. Many share one carcass.
- **For the animator:** Basking with the jaws open (gaping) is the default on sandbanks. Only eyes and nostrils show in the water. The lunge must be fast: about half a second.
- **Clips:** the crocodile set (9 clips) plus its own: Gape, SlideIn, DeathRoll, LungeFromWater.

### African wild dog (*Lycaon pictus*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| dog type (shared skeleton) | 0.7 m tall, 1.0 m long, 25 kg | walk 5, trot 14, run 54, top 65 km/h | pack, 6–20 | crepuscular (peaks 6-9, 16-19) |

- **Moves:** Brisk trot almost all the time; long chases at a steady high speed. Gaits: Walk, Trot, Lope, Gallop.
- **Vehicle** (alert inside 30 m, never closer than 40 m): stops, faces you and watches. **On foot** (alert at 200 m): walks away at its own pace. Curious about vehicles, may come close. On foot the pack watches, then moves off; no record of hunting people.
- **Feeds and hunts:** Cooperative chases over several kilometres; impala, gazelle, young wildebeest; very high success rate. Pups and the den guard are fed by regurgitation.
- **For the animator:** Large round ears always moving. Before a hunt the pack does a noisy greeting ceremony (twittering, nose to nose). Pied coat: no two the same, so each dog needs its own texture variant.
- **Clips:** the dog type set (13 clips) plus its own: Greet, Twitter, Regurgitate, DenPlay.

### African bush elephant (*Loxodonta africana*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| elephant (own skeleton) | 3.2 m tall, 6.0 m long, 6000 kg | walk 6, trot 9, run 16, top 24 km/h | family, 1–25 | cathemeral (peaks 6-11, 15-19) |

- **Moves:** Never gallops or jumps: walk, then a fast amble at most. Feet roll heel to toe. Can cross rivers swimming with the trunk as a snorkel. Gaits: Walk, FastWalk, Amble.
- **Vehicle** (alert inside 30 m, never closer than 30 m): stops, faces you and watches. **On foot** (alert at 150 m): warns (stare, ears out, head shake), then bluff-charges and stops short if you keep coming. Usually tolerant of vehicles. Too close, or near calves, it spreads its ears, shakes its head and mock-charges with dust. A real charge (ears pinned, trunk curled) is rare.
- **Feeds and hunts:** Grazes grass, strips bark, pushes trees over. Drinks up to 200 L a day by sucking water into the trunk and squirting it into the mouth.
- **For the animator:** The trunk needs its own bone chain (rig family note). Ears flap to cool down. Families move with the matriarch in front and calves under the adults. Bulls in musth: temporal gland streak, tense walk.
- **Clips:** the elephant set (11 clips) plus its own: EarFlap, TrunkSwing, DustBath, MudWallow, Trumpet, ShakeHead, PushTree, Suckle.

### Eastern black rhino (*Diceros bicornis michaeli*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| rhino (own skeleton) | 1.6 m tall, 3.3 m long, 1100 kg | walk 5, trot 14, run 36, top 54 km/h | solitary, 1–2 | crepuscular (peaks 5-8, 17-19) |

- **Moves:** Surprisingly agile for its size: trots with high steps, spins on the spot, gallops to 15 m/s. Gaits: Walk, Trot, Gallop.
- **Vehicle** (alert inside 80 m, never closer than 50 m): runs away. **On foot** (alert at 200 m): warns first, then charges for real if you keep coming or surprise it close. Shy of vehicles in the Mara: trots off with the tail up. On foot it charges on smell or sound, often without seeing what it charges.
- **Feeds and hunts:** Browses with a hooked upper lip on shrubs and acacia in thicket. Mostly active at dawn, dusk and night.
- **For the animator:** Short-sighted: lifts the head and swings it to smell and listen before acting. Mother and calf: the calf walks behind (white rhino calves walk in front; don't mix them up).
- **Clips:** the rhino set (12 clips) plus its own: Snort, HornSwipe, SprayUrine, DungKick.

### Common hippopotamus (*Hippopotamus amphibius*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| hippo (own skeleton) | 1.5 m tall, 3.4 m long, 1500 kg | walk 3, trot 7, run 22, top 29 km/h | pod, 1–40 | nocturnal (peaks 8-17) |

- **Moves:** Lumbering walk on land, but runs at 8 m/s. Doesn't really swim: walks and bounces along the river bottom. Gaits: Walk, Gallop, BottomWalk.
- **Vehicle** (alert inside 20 m, never closer than 30 m): walks away at its own pace. **On foot** (alert at 60 m): warns first, then charges for real if you keep coming or surprise it close. In water it watches, grunts and dives. On land at night, between a hippo and the water is the most dangerous place to stand: it charges straight through.
- **Feeds and hunts:** Leaves the river at dusk and walks kilometres to graze, returns before dawn. Grass is cropped with the lips.
- **For the animator:** The gaping yawn is a threat display, not tiredness. Surface: ears flick water off, nostrils open with a spray. Skin looks wet and pinkish (red 'blood sweat').
- **Clips:** the hippo set (8 clips) plus its own: Yawn, Submerge, Surface, DungSpray, SpinFight.

### Masai giraffe (*Giraffa tippelskirchi*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| giraffe (own skeleton) | 3.3 m tall, 4.7 m long, 1200 kg | walk 5, trot 11, run 36, top 58 km/h | herd, 1–20 | diurnal (peaks 6-18) |

- **Moves:** Walks with a pace: both legs on one side move together. The gallop is rocking: front and back legs alternate, the neck pumping. Gaits: Pace, Gallop.
- **Vehicle** (alert inside 25 m, never closer than 20 m): stops, faces you and watches. **On foot** (alert at 100 m): walks away at its own pace. Watches vehicles from above and stays calm. On foot it stares, then walks away; a kick can kill a lion, but it doesn't attack people.
- **Feeds and hunts:** Browses acacia tops with a long, dark tongue that wraps round thorny shoots. Drinks with the forelegs splayed, the most vulnerable pose.
- **For the animator:** The neck rig may need extra bones (rig family note). Neck swings counter to the stride. Males 'neck' (swing heads at each other) in slow, heavy blows.
- **Clips:** the giraffe set (9 clips) plus its own: SplayDrink, Necking, Ruminate, Ossicone.

### Cape buffalo (*Syncerus caffer caffer*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| buffalo (own skeleton) | 1.5 m tall, 3.0 m long, 700 kg | walk 5, trot 11, run 32, top 58 km/h | herd, 1–300 | cathemeral (peaks 6-10, 16-19) |

- **Moves:** Heavy, steady walk in herds; gallops in a stampede when spooked. Gaits: Walk, Trot, Gallop.
- **Vehicle** (alert inside 25 m, never closer than 25 m): stops, faces you and watches. **On foot** (alert at 100 m): warns first, then charges for real if you keep coming or surprise it close. Herds stare at vehicles, noses up. Old bulls on their own ('dagga boys') are short-tempered: on foot they charge, sometimes from ambush in thicket.
- **Feeds and hunts:** Bulk grazer of long grass, needs water daily. A herd will turn and mob lions to rescue a calf.
- **For the animator:** Stare pose: head up, nose lifted, the whole herd facing you. Oxpeckers on the back (separate small bird actors). Mud-caked skin variant after wallowing.
- **Clips:** the buffalo set (11 clips) plus its own: Wallow, Ruminate, MobLion, NoseUp.

### Western white-bearded wildebeest (*Connochaetes mearnsi*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| horse type (shared skeleton) | 1.3 m tall, 2.2 m long, 220 kg | walk 6, trot 14, run 36, top 79 km/h | herd, 10–10000 | diurnal (peaks 6-18) |

- **Moves:** Walks in long single-file columns during the migration; canters with the head down; bucks and spins when startled. Gaits: Walk, Trot, Canter, Gallop.
- **Vehicle** (alert inside 20 m, never closer than 15 m): walks away at its own pace. **On foot** (alert at 80 m): runs away. Moves off from vehicles in a wave. On foot it runs, then stops and looks back: a classic wildebeest habit.
- **Feeds and hunts:** Grazes short grass, follows the rain. At the river crossings thousands bunch at the bank, then plunge in after one goes.
- **For the animator:** Herd behaviour drives everything: columns, milling at the bank, the leap off the cutbank, swimming with only heads showing. Bulls hold small territories and do a rocking-canter display.
- **Clips:** the horse type set (20 clips) plus its own: Buck, HeadToss, RiverLeap, SwimCross, Calve.

### Plains zebra (*Equus quagga boehmi*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| horse type (shared skeleton) | 1.35 m tall, 2.3 m long, 300 kg | walk 5, trot 14, run 36, top 65 km/h | harem, 5–2000 | diurnal (peaks 6-18) |

- **Moves:** Horse-like walk and gallop; groups keep together in their family band even inside huge herds. Gaits: Walk, Trot, Canter, Gallop.
- **Vehicle** (alert inside 20 m, never closer than 15 m): walks away at its own pace. **On foot** (alert at 80 m): runs away. Moves off from vehicles. On foot it bolts; stallions bite and kick hard at predators.
- **Feeds and hunts:** Grazes taller, coarser grass than wildebeest, so they move together through the plains. Crosses the rivers with the wildebeest.
- **For the animator:** Stripes: each animal needs its own pattern (one model per species, texture variants per animal). Dust rolling, mutual grooming (two zebra resting chins on each other's backs) and the bray call.
- **Clips:** the horse type set (20 clips) plus its own: Bite, Bray, SwimCross, MutualGroom.

### Topi (*Damaliscus lunatus jimela*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| horse type (shared skeleton) | 1.2 m tall, 2.0 m long, 120 kg | walk 5, trot 14, run 40, top 68 km/h | herd, 2–50 | diurnal (peaks 6-18) |

- **Moves:** Long-faced, high-shouldered antelope with a smooth, fast gallop. Gaits: Walk, Trot, Canter, Gallop.
- **Vehicle** (alert inside 30 m, never closer than 15 m): stops, faces you and watches. **On foot** (alert at 100 m): runs away. Watches vehicles from a termite mound. On foot it snorts and flees.
- **Feeds and hunts:** Grazes green grass; males stand on termite mounds to mark and watch their territory.
- **For the animator:** The termite-mound sentinel pose is its trademark: standing still for long periods, then a slow head turn. Purplish patches on the shoulders and thighs.
- **Clips:** the horse type set (20 clips) plus its own: MoundStand, Butt.

### Common eland (*Taurotragus oryx pattersonianus*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| horse type (shared skeleton) | 1.6 m tall, 3.0 m long, 600 kg | walk 5, trot 11, run 32, top 40 km/h | herd, 2–60 | diurnal (peaks 6-10, 15-18) |

- **Moves:** Ox-like and heavy, yet clears 2.5 m from standing. Prefers a steady trot to a gallop. Gaits: Walk, Trot, Gallop, Jump.
- **Vehicle** (alert inside 60 m, never closer than 20 m): runs away. **On foot** (alert at 200 m): runs away. The shyest of the big antelope: trots away from vehicles at a long range. On foot it flees.
- **Feeds and hunts:** Browses and grazes; breaks branches with its horns to reach leaves.
- **For the animator:** Big males click their knees when they walk (a sound cue tied to the walk cycle). Dewlap swings. Herds trot off in a line.
- **Clips:** the horse type set (20 clips) plus its own: Jump, KneeClick, Butt.

### Coke's hartebeest (*Alcelaphus buselaphus cokii*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| horse type (shared skeleton) | 1.25 m tall, 2.0 m long, 150 kg | walk 5, trot 14, run 40, top 68 km/h | herd, 2–20 | diurnal (peaks 6-18) |

- **Moves:** Sloping back and a long face; an odd, bounding gallop. Gaits: Walk, Trot, Canter, Gallop.
- **Vehicle** (alert inside 40 m, never closer than 15 m): stops, faces you and watches. **On foot** (alert at 120 m): runs away. Stands and watches vehicles; one sentinel stays alert while others graze. On foot it flees.
- **Feeds and hunts:** Grazes coarse grass and can go long without water.
- **For the animator:** Narrow face and bracket-shaped horns. Also uses termite mounds as lookouts.
- **Clips:** the horse type set (20 clips) plus its own: MoundStand.

### Defassa waterbuck (*Kobus ellipsiprymnus defassa*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| antelope (shared skeleton) | 1.25 m tall, 2.1 m long, 230 kg | walk 4, trot 11, run 29, top 47 km/h | herd, 2–30 | diurnal (peaks 6-18) |

- **Moves:** Heavy-bodied, shaggy antelope; never far from water and will run into it to escape. Gaits: Walk, Trot, Gallop.
- **Vehicle** (alert inside 25 m, never closer than 15 m): stops, faces you and watches. **On foot** (alert at 80 m): runs away. Watches vehicles. On foot it flees, often into the river or reed beds.
- **Feeds and hunts:** Grazes along rivers and marshes; its musky smell makes predators less keen.
- **For the animator:** White ring around the rump (a must for identification). Shaggy coat needs groom-friendly fur cards.
- **Clips:** the antelope set (16 clips) plus its own: WadeIn.

### Impala (*Aepyceros melampus*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| antelope (shared skeleton) | 0.85 m tall, 1.3 m long, 55 kg | walk 5, trot 13, run 43, top 58 km/h | herd, 5–100 | diurnal (peaks 6-18) |

- **Moves:** Light, springy walk; escapes with huge leaps (3 m high, 10 m long) in all directions. Gaits: Walk, Trot, Gallop, Leap.
- **Vehicle** (alert inside 20 m, never closer than 15 m): stops, faces you and watches. **On foot** (alert at 60 m): runs away. Watches vehicles calmly near camps. On foot the herd explodes in leaps, then regroups.
- **Feeds and hunts:** Grazes in the wet season and browses in the dry season.
- **For the animator:** The scatter leap with legs kicked out behind is the signature clip. Rutting males roar and chase in May–June.
- **Clips:** the antelope set (16 clips) plus its own: Leap, ScatterLeap, RutRoar.

### Thomson's gazelle (*Eudorcas thomsonii*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| antelope (shared skeleton) | 0.65 m tall, 1.0 m long, 22 kg | walk 5, trot 14, run 50, top 72 km/h | herd, 5–60 | diurnal (peaks 6-18) |

- **Moves:** Small and fast; stots (bounces on stiff legs) to show predators it is fit. Gaits: Walk, Trot, Gallop, Stot.
- **Vehicle** (alert inside 20 m, never closer than 15 m): stops, faces you and watches. **On foot** (alert at 60 m): runs away. Watches vehicles. On foot it stots and flees.
- **Feeds and hunts:** Grazes short grass; a prime prey of cheetah.
- **For the animator:** Tail flicks constantly. Black side stripe. Stotting is a key clip for chase scenes.
- **Clips:** the antelope set (16 clips) plus its own: Stot, TailFlick.

### Grant's gazelle (*Nanger granti*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| antelope (shared skeleton) | 0.85 m tall, 1.4 m long, 60 kg | walk 5, trot 14, run 47, top 68 km/h | herd, 5–30 | diurnal (peaks 6-18) |

- **Moves:** Like a larger Thomson's gazelle; stots less. Gaits: Walk, Trot, Gallop, Stot.
- **Vehicle** (alert inside 20 m, never closer than 15 m): stops, faces you and watches. **On foot** (alert at 70 m): runs away. Watches vehicles. On foot it flees.
- **Feeds and hunts:** Grazes and browses; can live in drier areas without drinking.
- **For the animator:** White rump patch extends above the tail (Thomson's doesn't). Males spar with long lyre-shaped horns.
- **Clips:** the antelope set (16 clips) plus its own: Stot, HornSpar.

### Common warthog (*Phacochoerus africanus*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| warthog (own skeleton) | 0.7 m tall, 1.3 m long, 75 kg | walk 4, trot 11, run 32, top 47 km/h | family, 1–16 | diurnal (peaks 7-17) |

- **Moves:** Trots with the tail straight up like an antenna, the family in a line. Gaits: Walk, Trot, Run.
- **Vehicle** (alert inside 15 m, never closer than 10 m): walks away at its own pace. **On foot** (alert at 50 m): runs away. Moves off from vehicles. On foot it runs, but a cornered boar uses its tusks.
- **Feeds and hunts:** Grazes on its knees (calloused pads) and roots for bulbs. Sleeps in old aardvark burrows.
- **For the animator:** Enters burrows backwards so the tusks face out. Kneel-graze and tail-up run are both must-have clips.
- **Clips:** the warthog set (9 clips) plus its own: TailUpRun, KneelGraze, Root, ReverseIntoBurrow, Wallow.

### Kirk's dik-dik (*Madoqua kirkii*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| antelope (shared skeleton) | 0.38 m tall, 0.65 m long, 5 kg | walk 4, trot 9, run 29, top 41 km/h | pair, 1–2 | crepuscular (peaks 6-9, 16-19) |

- **Moves:** Tiny, delicate antelope; escapes in a zigzag run. Gaits: Walk, Trot, Run, Zigzag.
- **Vehicle** (alert inside 10 m, never closer than 10 m): runs away. **On foot** (alert at 30 m): runs away. Flees vehicles and people with a whistle call ('zik-zik').
- **Feeds and hunts:** Browses leaves and shoots in thicket; pairs keep a small territory for life.
- **For the animator:** Large dark eye glands (used to mark twigs), mobile snout. Pairs stay close together.
- **Clips:** the antelope set (16 clips) plus its own: Zigzag, Whistle, DungMark.

### Klipspringer (*Oreotragus oreotragus*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| antelope (shared skeleton) | 0.55 m tall, 0.9 m long, 12 kg | walk 4, trot 9, run 25, top 40 km/h | pair, 1–3 | diurnal (peaks 6-11, 15-18) |

- **Moves:** Stands and hops on the tips of its hooves on rocks; very sure-footed. Gaits: Walk, Trot, Bound.
- **Vehicle** (alert inside 25 m, never closer than 15 m): stops, faces you and watches. **On foot** (alert at 60 m): runs away. Freezes on a rock and watches vehicles. On foot it bounds up the rocks.
- **Feeds and hunts:** Browses on kopjes and escarpments.
- **For the animator:** Hoof-tip stance and rock-to-rock hops need IK on uneven rock. One animal often stands guard on a high rock.
- **Clips:** the antelope set (16 clips) plus its own: TipToeStand, RockHop.

### Black-backed jackal (*Lupulella mesomelas*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| dog type (shared skeleton) | 0.45 m tall, 0.8 m long, 9 kg | walk 6, trot 13, run 36, top 54 km/h | pair, 1–4 | crepuscular (peaks 5-9, 16-20) |

- **Moves:** Light, quick trot; darts in and out at kills. Gaits: Walk, Trot, Lope, Gallop.
- **Vehicle** (alert inside 15 m, never closer than 10 m): carries on as if you weren't there. **On foot** (alert at 60 m): walks away at its own pace. Ignores vehicles. On foot it moves off.
- **Feeds and hunts:** Scavenges from lion and hyena kills, hunts rodents, insects and young gazelle; eats fruit.
- **For the animator:** Pounce on rodents (mouse jump). Dart-in clip for stealing scraps among bigger predators.
- **Clips:** the dog type set (13 clips) plus its own: Mouse, Howl, DartIn.

### Bat-eared fox (*Otocyon megalotis*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| dog type (shared skeleton) | 0.35 m tall, 0.55 m long, 4 kg | walk 4, trot 11, run 32, top 47 km/h | family, 1–6 | crepuscular (peaks 6-9, 16-20) |

- **Moves:** Small and low; turns fast in a zigzag when chased. Gaits: Walk, Trot, Run, Zigzag.
- **Vehicle** (alert inside 15 m, never closer than 10 m): stops, faces you and watches. **On foot** (alert at 50 m): runs away. Watches vehicles. On foot it runs to its den.
- **Feeds and hunts:** Eats mostly harvester termites and beetles, found by listening with the huge ears, then dug out.
- **For the animator:** Ear-listening clip (head low, ears forward, turning) is the signature. Families rest together at the den mouth.
- **Clips:** the dog type set (13 clips) plus its own: EarListen, Dig, DenRest.

### Serval (*Leptailurus serval*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| big cat (shared skeleton) | 0.55 m tall, 0.8 m long, 12 kg | walk 4, trot 11, run 32, top 50 km/h | solitary, 1–3 | crepuscular (peaks 6-9, 16-20) |

- **Moves:** Long-legged, small cat that walks through tall grass with the head up. Gaits: Walk, Trot, Gallop, Leap.
- **Vehicle** (alert inside 20 m, never closer than 20 m): stops, faces you and watches. **On foot** (alert at 60 m): walks away at its own pace. Watches vehicles briefly. On foot it moves off into the grass.
- **Feeds and hunts:** Hunts rodents and birds by listening, then a high, arcing pounce (up to 3 m) landing with the forepaws.
- **For the animator:** Huge ears and the high pounce. Often seen in marsh grass at dawn.
- **Clips:** the big cat set (19 clips) plus its own: HighPounce, Listen.

### Caracal (*Caracal caracal*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| big cat (shared skeleton) | 0.45 m tall, 0.9 m long, 15 kg | walk 4, trot 11, run 36, top 58 km/h | solitary, 1 | nocturnal (peaks 5-7, 18-20) |

- **Moves:** Sleek, muscular small cat; leaps straight up to snatch birds in flight. Gaits: Walk, Trot, Gallop, Leap.
- **Vehicle** (alert inside 30 m, never closer than 25 m): runs away. **On foot** (alert at 100 m): runs away. Flees vehicles; rarely seen.
- **Feeds and hunts:** Hunts birds, hyrax and small antelope by stalking and leaping.
- **For the animator:** Black ear tufts flick for signalling. The vertical bird leap is the signature clip.
- **Clips:** the big cat set (19 clips) plus its own: BirdLeap, EarTuftFlick.

### Honey badger (*Mellivora capensis*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| honey badger (own skeleton) | 0.28 m tall, 0.75 m long, 10 kg | walk 4, trot 7, run 18, top 25 km/h | solitary, 1–2 | nocturnal (peaks 5-8, 18-20) |

- **Moves:** Low, flat-backed trot; digs very fast. Gaits: Walk, Trot, Run.
- **Vehicle** (alert inside 10 m, never closer than 15 m): carries on as if you weren't there. **On foot** (alert at 40 m): warns first, then charges for real if you keep coming or surprise it close. Ignores vehicles. On foot it is famously fearless: rattles and charges much bigger animals.
- **Feeds and hunts:** Digs for rodents, scorpions and larvae; raids beehives; eats snakes.
- **For the animator:** Silver back and black underside. Threat display: hair raised, tail up, rattling growl.
- **Clips:** the honey badger set (7 clips) plus its own: Dig, Threat, RattleCharge.

### Olive baboon (*Papio anubis*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| primate (shared skeleton) | 0.7 m tall, 0.8 m long, 24 kg | walk 4, trot 11, run 29, top 43 km/h | troop, 10–80 | diurnal (peaks 7-17) |

- **Moves:** Knuckle-walks on all fours; climbs trees and rocks to sleep. Infants ride on the mother's back. Gaits: Walk, Gallop, Climb.
- **Vehicle** (alert inside 10 m, never closer than 10 m): carries on as if you weren't there. **On foot** (alert at 40 m): warns (stare, ears out, head shake), then bluff-charges and stops short if you keep coming. Ignores vehicles, but steals from open vehicles and camps. On foot big males bluff-charge and bare long canines.
- **Feeds and hunts:** Digs grass corms, eats fruit, insects, and sometimes kills young gazelle.
- **For the animator:** The rig needs hands and a tail chain added by hand (rig family note). Yawn shows the canines (a threat). Grooming circles are a common resting scene.
- **Clips:** the primate set (10 clips) plus its own: InfantRide, Yawn, SentinelSit.

### Vervet monkey (*Chlorocebus pygerythrus*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| primate (shared skeleton) | 0.3 m tall, 0.5 m long, 5 kg | walk 4, trot 9, run 25, top 40 km/h | troop, 5–40 | diurnal (peaks 7-17) |

- **Moves:** Quick on the ground and in trees; leaps between branches. Gaits: Walk, Gallop, Climb, Leap.
- **Vehicle** (alert inside 10 m, never closer than 10 m): carries on as if you weren't there. **On foot** (alert at 30 m): walks away at its own pace. Ignores vehicles and steals from camp (doc 14 side job). On foot it moves off.
- **Feeds and hunts:** Eats fruit, flowers, seeds, insects and anything left on a table.
- **For the animator:** Different alarm calls for eagles, leopards and snakes (look up, climb, stand and peer). Black face with a white brow band.
- **Clips:** the primate set (10 clips) plus its own: Leap, AlarmCall.

### Martial eagle (*Polemaetus bellicosus*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| flier (shared skeleton) | 0.8 m tall, 0.8 m long, 4.5 kg | flies at about 54 km/h | pair, 1–2 | diurnal (peaks 8-16) |

- **Moves:** Soars high on flat wings; perches on tall dead trees. Gaits: Perch, Flap, Glide, Soar.
- **Vehicle** (alert inside 40 m, never closer than 20 m): stops, faces you and watches. **On foot** (alert at 150 m): runs away. Watches vehicles from its perch. On foot it flies off.
- **Feeds and hunts:** Stoops from height onto guineafowl, hyrax, young antelope and monitor lizards.
- **For the animator:** Mantling (wings spread over prey) after a kill. Wingspan up to about 2.4 m.
- **Clips:** the flier set (8 clips) plus its own: Stoop, Mantle.

### Secretarybird (*Sagittarius serpentarius*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| ground bird (shared skeleton) | 1.3 m tall, 1.3 m long, 4 kg | walk 3, trot 6, run 18, top 29 km/h; flies at about 43 km/h | pair, 1–2 | diurnal (peaks 7-17) |

- **Moves:** Walks 20–30 km a day on long legs; flies well but rarely. Gaits: Walk, Run, Flap, Glide.
- **Vehicle** (alert inside 30 m, never closer than 15 m): walks away at its own pace. **On foot** (alert at 100 m): walks away at its own pace. Walks away from vehicles. On foot it walks or runs off, taking flight only if pushed.
- **Feeds and hunts:** Kills snakes, lizards and rodents by stamping on them with rapid kicks.
- **For the animator:** The stomp strike is fast (about 15 ms contact): blend a run-up with repeated kicks. Crest quills lift when excited.
- **Clips:** the ground bird set (10 clips) plus its own: Stomp, CrestRaise.

### Kori bustard (*Ardeotis kori*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| ground bird (shared skeleton) | 1.2 m tall, 1.2 m long, 12 kg | walk 3, trot 6, run 14, top 22 km/h; flies at about 43 km/h | solitary, 1–3 | diurnal (peaks 7-17) |

- **Moves:** Slow, stately walk; one of the heaviest flying birds and flies only when it has to. Gaits: Walk, Run, Flap.
- **Vehicle** (alert inside 25 m, never closer than 15 m): walks away at its own pace. **On foot** (alert at 80 m): walks away at its own pace. Walks away from vehicles. On foot it walks or runs off.
- **Feeds and hunts:** Eats insects, small reptiles and seeds; often follows grazing herds or fires.
- **For the animator:** Breeding males puff the neck into a white balloon and fan the tail (the display is the signature clip).
- **Clips:** the ground bird set (10 clips) plus its own: PuffDisplay.

### Grey crowned crane (*Balearica regulorum*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| ground bird (shared skeleton) | 1.0 m tall, 1.0 m long, 3.5 kg | walk 3, trot 5, run 14, top 22 km/h; flies at about 43 km/h | pair, 2–30 | diurnal (peaks 6-18) |

- **Moves:** Elegant walk through marsh and grassland; strong flier. Gaits: Walk, Run, Flap, Glide.
- **Vehicle** (alert inside 25 m, never closer than 15 m): stops, faces you and watches. **On foot** (alert at 80 m): walks away at its own pace. Watches vehicles. On foot it walks off, then flies.
- **Feeds and hunts:** Eats seeds, insects and frogs; stamps to flush insects.
- **For the animator:** Pairs dance (bow, leap, wing spread). Golden crest moves with the head. Roosts in trees.
- **Clips:** the ground bird set (10 clips) plus its own: Dance, Bow, Honk.

### Southern ground hornbill (*Bucorvus leadbeateri*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| ground bird (shared skeleton) | 1.0 m tall, 1.0 m long, 4 kg | walk 3, trot 6, run 18, top 25 km/h; flies at about 36 km/h | family, 2–8 | diurnal (peaks 6-17) |

- **Moves:** Walks most of the day in a small family group; flies to roost. Gaits: Walk, Run, Flap.
- **Vehicle** (alert inside 25 m, never closer than 15 m): carries on as if you weren't there. **On foot** (alert at 80 m): walks away at its own pace. Ignores vehicles. On foot it walks off.
- **Feeds and hunts:** Hunts insects, reptiles, frogs and small mammals on foot; strikes with the bill.
- **For the animator:** Red throat pouch inflates for the deep booming call at dawn (sound cue). Eyelashes and black-and-white wing tips visible in flight.
- **Clips:** the ground bird set (10 clips) plus its own: BoomCall, Probe.

### Lilac-breasted roller (*Coracias caudatus*)

| Skeleton | Size | Speed | Group | Active |
|---|---|---|---|---|
| flier (shared skeleton) | 0.25 m tall, 0.37 m long, 0.1 kg | flies at about 43 km/h | pair, 1–2 | diurnal (peaks 7-17) |

- **Moves:** Perches on bare branches, dead stumps and telegraph-like snags; flies in short sorties. Gaits: Perch, Flap, Glide.
- **Vehicle** (alert inside 10 m, never closer than 10 m): carries on as if you weren't there. **On foot** (alert at 40 m): walks away at its own pace. Ignores vehicles at a close range. On foot it moves to another perch.
- **Feeds and hunts:** Drops from a perch onto insects, lizards and scorpions, then returns.
- **For the animator:** The rolling display flight (side-to-side dives) gives it its name. Colour is iridescent: needs a proper sheen in the material.
- **Clips:** the flier set (8 clips) plus its own: RollDisplay, PerchScan.
