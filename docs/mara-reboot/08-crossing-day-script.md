# 08: "Crossing Day", the first-hour script

This is the script for the vertical slice (doc 05): one August morning drive on the real Mara–Talek tile. Each beat
lists what happens, the dialogue (with player choices), what it teaches, and the system hook
(`UMaraDriveSubsystem`, `UMaraRadioSubsystem` and `UMaraVehicleStateComponent` in `unreal/Source/MaraCore`).
Play time is about 60 minutes; game time runs 05:40–09:45.

**Language notes:** guides switch between English (with guests), Swahili (with colleagues) and Maa (with the
tracker). Swahili lines here are common phrases. Maa lines are kept to well-known greetings and thanks, and must
be **checked by a Maa-speaking consultant before recording**. All radio code words are **invented for the game**, not
real guides' codes.

## Cast

| Character | Role | Voice |
|---|---|---|
| **You** (player-named; default *Lemaiyan*) | Junior guide, first solo reserve trip | Calm, a bit nervous; the player picks the tone |
| **Saitoti** | Maasai spotter/tracker in the front seat, older than you | Dry humour, few words, sees everything first |
| **Mama Njeri** | Head guide, on the camp radio | Warm but exacting; your mentor |
| **Kamau** | A rival guide from a budget operator (pop-top van) | Friendly, loud, always at the busiest sighting |
| **Ranger Chebet** | Reserve ranger | Polite, firm |
| **Arjun & Priya** | First-timers (`FirstTimer`) | Arjun wants lions; Priya wants "anything with babies" |
| **Lars** | Photographer (`Photographer`) | Precise, wants light and angles, quietly judges you |
| **Margaret** | Nervous guest (`Nervous`), Priya's mother | Polite; hates being close to big animals |

## Beat 1, 05:40: the yard (5 min, tutorial)

*Pre-dawn at the camp's vehicle yard. The Kifaru LX is under a light; Saitoti is already wiping dust off the seats.*

- **Saitoti:** "Sopa." *(Maa greeting)*
- **Choice:**
  - "Ipa. Ready?" → Saitoti: "The car is ready. Are *you*?"
  - "Morning! Big day!" → Saitoti: "Every day is big for the animals. For us it's just early."
- **Mama Njeri (radio):** "Lemaiyan, it's your first reserve trip with guests. Check the car properly. The reserve
  doesn't forgive a flat battery at a crossing."

**Daily check minigame:** tyres (one is soft, so pump it), radiator (grass seeds, so clean it), fuel (top up to
130 L at the bunker), spare tyre, cool box.
- **Hook:** `CompleteDailyCheck()` lowers fault chances all day.
- Skipping the check gives a line from Saitoti: "Pole pole is for driving, not for checking."

## Beat 2, 06:00: meeting the guests (4 min)

*Coffee by the fire. Guests arrive with cameras and fleece jackets.*

- **Arjun:** "So, lions today? Like, guaranteed?"
- **Choice (teaches honest expectations):**

  | Choice | Reply | Hook |
  |---|---|---|
  | **Honest:** "Nothing's guaranteed. That's why it's special. But this time of year, our chances are good." | Lars nods: "Good answer." | All guests: small trust gain (`InterpretationWeight` bonus primed) |
  | **Overpromise:** "Definitely! I know exactly where they are." | Saitoti looks at the ground | If no lions by the end of the drive, Arjun's satisfaction takes a broken-promise penalty |
  | **Joke:** "Guaranteed? Only the dust." | Priya laughs | Margaret stays nervous |

- **Margaret:** "Will we be… very close to things?"
  - "Only as close as is safe and fair to the animal." → her fear drops
  - "Close enough to smell them!" → her fear rises
- **Lars:** "I'd like the left side, row three. And the sun behind us, if you can manage it."
  - **Seat plan screen:** the photographer's side matters for positioning later.

## Beat 3, 06:15: the drive in (8 min, driving tutorial)

*North edge of the hero tile. Murram track and long grass; the river is a line of trees in the distance.*

- **On-screen prompts:**
  - stay on the track: it's reserve rules, and the ranger's car is visible on a ridge;
  - drive slowly to spot;
  - use the binoculars.
- **Saitoti** spots first, every time, unless the player is faster:
  - "Kushoto." *(left)* Topi on a termite mound (sentinel behaviour).
  - **Interpretation choice:** "Why does it stand up there?"
    - "To watch for predators. And to show off to the females." → good interpretation, +0.6
    - "It likes the view." → +0.2; Priya: "Cute."
  - **Hook:** `ReportSighting({Species: Topi, Behaviour: Resting, ClosestDistanceM: 35, OtherVehicles: 0, Interpretation: 0.6})`
- **The radio crackles (camp channel), Mama Njeri:** "Lemaiyan, Kamau says *Mfalme* near the Talek."
  - **Teaching:** "*Mfalme* means the king. You'll learn the codes." → `LearnCodeWord("Mfalme")`
  - From then on the subtitle shows "Mfalme (lion)".

## Beat 4, 06:40: lions on the Talek (10 min, sighting etiquette)

*Pride of 9 resting in croton bushes near the Talek confluence. Three vehicles are already there, Kamau's van among
them, parked broadside.*

- **Choice of approach (teaches positioning):**

  | Choice | Result |
  |---|---|
  | **Wait your turn** behind the others and take the gap with the sun behind you | Lars gets the shot; stress stays low |
  | **Squeeze in** at 12 m (min approach 20 m) | Breach, lion stress up, cubs move into the bush; Margaret scared; Kamau shouts "Eh, take it easy!" |
  | **Drive past** and try your luck elsewhere | Arjun disappointed (wishlist) |

- **Engine off** prompt: an idling engine raises noise; Saitoti: "The engine, my friend."
- **Behaviour roll:** 70% Resting, 20% YoungPresent (cubs suckling: Priya's wish), 10% Interaction.
- **Interpretation moment** (choose 2 of 4 facts; correct facts come from the field journal):
  - "Lions rest up to 20 hours a day." ✔
  - "The males do most of the hunting." ✘ → Lars: "I read the females do?" (−0.1)
  - "Those cubs are about three months old: look at the spots on their legs." ✔
  - "Lionesses in a pride often nurse each other's cubs." ✔
- **Hook:** `ReportSighting({Lion, YoungPresent|Resting, distance, OtherVehicles: 3, Noise: engine?, Interpretation})`
- **Leaving:** if you leave quietly and give your gap to the next car, `PlayerHelpedVehicle` / goodwill goes up.

## Beat 5, 07:15: the herds gather (8 min, reading the crossing)

*East rise lookout (doc 05: UE (464 160, 501 293)). Below, about 2,000 wildebeest and zebra press towards the river.
A column moves along the bank between Crossing B ("the drop") and Crossing C.*

- **Saitoti** (binoculars): "They're thinking. Not yet."
- **Teaching (reading the herd):**
  - heads up, bunching, dust;
  - zebras at the front;
  - crocodiles in the pool below Crossing C;
  - the herd keeps walking along the bank, which means they're still looking for a place to cross.
- **Choice: where to wait?**
  - **Crossing A** ("the gentle ford", below the Talek): easy access, a smaller crossing, fewer cars.
  - **Crossing B** ("the drop"): the dramatic leaps and the best photos, but it's where everyone goes.
  - **Crossing C**: a crocodile pool, high drama, and Margaret is upset by kills.
  - **Hook:** each choice sets the crossing-site probability and the rival traffic (`GuestOccupancy` August = 1.0).
- **Radio, reserve shared channel, Kamau:** "Ndugu, they're going at B! Come!"
  - That's not true yet: this is a rumour mechanic (`RivalShareChance`, reliability 0.5).
  - Saitoti: "Kamau sees crossings in his sleep."

## Beat 6, 07:30–08:30: the wait (time skips with choices; patience mechanic)

*Engine off on the bank, about 40 m back from the crossing line. Vehicles gather: 6, then 9, then 14.*

The patience meters (UI is diegetic: guests fidget, sigh, check phones) drain. Small moments refill them:
- a fish eagle calls, and you name it (+ Birder-style bonus for anyone who cares);
- a dung beetle rolling a ball near the car (the family/first-timer favourite);
- Saitoti's story of his grandfather's cattle crossing this river.

**The crossing-line moment (the core ethics test):** two vans from another camp park **on the far bank, right in the
herd's path**. The lead zebras stop and turn back.

| Choice | Result |
|---|---|
| **Radio the other guides** politely: "Wenzangu, mko kwa njia yao." *(Friends, you're in their path.)* | 60% chance they move and the herd tries again; goodwill up |
| **Call Ranger Chebet** on the reserve channel | The ranger comes over; the vans move; goodwill with the guilty camp down, with the ranger up |
| **Do nothing** | The herd turns back; no crossing today (it's realistic, and it happens) |
| **Drive across to "block better"** | Big breach; Ranger Chebet fines you; the guests see it |

**The crossing** (if it happens) is Mass herd simulation. The first animal commits, then a flood: dust, splashes,
crocodiles strike.
- The photo mode prompt appears for Lars.
- Margaret's fear peaks if a crocodile kill happens close by. A calm narration choice lowers it:
  "It's hard to watch. But it's why this place works. The crocodiles eat a few, the river feeds everything."
- **Hook:** `ReportSighting({Wildebeest, RiverCrossing, 40 m, OtherVehicles: 14, …})`. Value ×3.0; crowding
  penalties are real.

## Beat 7, 08:45: something small (5 min, the cool-down)

*Leaving the crowd. A lugga crossing on the way back.*

- **The puncture** (scripted if `bDailyCheckDone == false`, otherwise a 20% roll): an acacia thorn.
  - **Hook:** `OnFault("Puncture")`.
  - **On-foot safety check:** scan for lions first. Saitoti watches the bush. Guests must stay seated.
  - **Tyre-change minigame:** 20 game minutes. Getting out without checking is a breach and scares Margaret.
- **Alternative if there's no puncture:** a bush breakfast stop on the west high ground (doc 05). Choose the spot:
  sightlines, shade, no buffalo in the thicket.

## Beat 8, 09:20: the lady in the tree (optional, rare, 5 min)

Only if the player is lucky or has followed signs:
- vervets alarm-calling;
- a fresh impala drag mark across the track toward the sausage trees in the lugga.

**Saitoti:** "*Rosette.*" *(invented code: leopard)*. A leopard is on a branch with a kill.

- **The test:** others will follow if you radio it.
  - **Share** it: goodwill up, a crowd arrives, the leopard comes down and leaves.
  - **Keep it quiet** for 10 minutes for your guests, then share: a fair balance.
  - **Don't share at all:** goodwill down, but your guests got the best sighting of the trip.
- Lars gets the shot of the trip if you put the sun behind him.

## Beat 9, 09:45: back at camp (5 min, results)

*Brunch on the deck. Mama Njeri comes over.*

**End-of-drive screen** (`EndDrive(DrivingNoise)`):
- each guest's stars and a one-line review generated from what mattered to them;
- each guest's review and how it moves your performance rating (no tips: money is salary only, doc 07 §8);
- network and community goodwill changes;
- rule breaches listed;
- new journal entries: the Talek pride, the leopard's tree, crossing B's behaviour.

**Mama Njeri's debrief** depends on how you played:
- Clean, honest drive: "You didn't need to be close. You needed to be right. Good."
- Breaches: "The guests may love you today. The lions will remember you all season." (Habituation fell.)
- Overpromised lions and got none: "Never promise what the bush hasn't promised you."

**Hook to the next slice:** "Tomorrow you're on the conservancy. Off-road rules, night drive. Rest."

## Dialogue system notes

- **Lines are data.** They live in `mara/data/DT_Dialogue.csv` (row struct `FMaraDialogueRow`; checked by `mara/sim/test_dialogue.py`) so
  writers and the Maa consultant can edit without code.
- **Voice:** record the Swahili and Maa lines with native speakers. Subtitles appear in the player's language; codes
  show decoded once learnt.
- **Guest barks** (fidgeting, "wow!", "is it safe?") come from archetype bark pools and trigger on satisfaction, fear
  and patience thresholds.
