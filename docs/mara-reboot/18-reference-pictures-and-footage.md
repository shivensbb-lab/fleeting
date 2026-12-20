# 18: Reference pictures and footage for the animals

What to feed the 3D generator and the animator so every animal starts from the right picture and the right motion. **Shiv's calls (2026-12-20): free stock pictures and footage first. Only where stock can't be found, generate** the picture or clip on his PC with **Open Generative AI** (Wan, MiniMax; §4).

**Licences:** Shiv isn't selling MARA, so non-commercial (NC) licences are fine for pictures, footage and models. **If he ever sells it, or earns from it, re-check every file and model in the credit list first:** NC files and NC models would then have to be replaced.

- **Pictures** go to image-to-3D: TRELLIS first, Hunyuan3D 2.1 if TRELLIS won't run (doc 13 §14).
- **Footage** goes to MoCapAnything (doc 13 §15).

Written by `mara/sim/reference_plan.py` from `DT_SpeciesBehaviour`, `DT_AnimClipSets` and `DT_Fauna`; `test_reference_plan.py` checks that every species and clip is covered and that this doc is up to date.

**In numbers:** 34 species need pictures (8 of them twice, male and female); 15 skeleton families need base-clip footage; 112 signature clips: 56 common on stock footage, 26 hard to find (expect the generated fallback), 30 small additive layers that need no footage. Pictures: expect the generated fallback for 7 species.

## 1. Where to look (free)

| Source | For | Licence | Notes |
|---|---|---|---|
| Shiv's own photos and video | pictures, footage | his own | the best source: any safari trip or zoo visit counts |
| Pexels | pictures, footage | Pexels License: free, no credit needed, may be modified | can't resell the files as they are; fine as model and motion reference |
| Pixabay | pictures, footage | Pixabay Content License: free, no credit needed, may be modified | same; skip anything marked AI-generated |
| Unsplash | pictures | Unsplash License: free, no credit needed | pictures only |
| Wikimedia Commons | pictures, footage | per file: CC0, public domain, CC BY or CC BY-NC | credit CC BY / BY-NC files; skip ND and, where you can, SA (see rules) |
| iNaturalist | pictures | per photo: CC0, CC BY or CC BY-NC (the site's default) | the biggest pool; good for exact subspecies (Masai giraffe, Coke's hartebeest); filter by licence |
| Flickr | pictures, some video | per file: filter to Creative Commons, then check the file | credit CC files |

Rules:
- **Check the licence on each file, not just the site.** Sites that mix licences (Commons, iNaturalist, Flickr) need a per-file check.
- **Fine for a game that isn't sold:** CC0, public domain, CC BY, CC BY-NC, and the Pexels, Pixabay and Unsplash licences.
- **Not allowed:** no-derivatives (ND: a model or motion made from it is a derivative), unclear licences, "editorial use only", YouTube or other rips, and AI-generated stock (ours is generated only as the fallback, so we know where it came from).
- **Share-alike (SA) only if nothing else works:** a model or motion made from it may have to be shared under the same licence.
- **Keep a credit list**: file, author, licence and link for every file used, even where no credit is required. It's the proof the file was allowed, and the CC BY ones go in the game's credits.
- **Nothing is bought.** Paid stock footage is out unless Shiv decides otherwise.
- The 3D generator and MoCapAnything only read a file to make our model or motion; nothing is trained on it.

## 2. Pictures for image-to-3D

**What makes a good picture** (real photos are rarely perfect, so pick the closest):
- **One adult, whole body**, nothing cut off, no other animal overlapping it.
- **Standing, near side-on to three-quarter**, all four legs visible and apart, head level, mouth closed.
- **Soft light**, overcast or open shade: hard sun bakes shadows into the colours that the prep then has to take out.
- **Sharp, high resolution** (at least 1500 px along the animal), no motion blur, no heavy grass hiding the feet.
- **Cut it out** with BiRefNet (MIT, local) onto plain grey before the 3D generator.
- **Check the markings below** and the proportions against the scale sheet (doc 17 §4).

**Views by body plan** (the first goes to the 3D generator; the rest help Blender with colour and checks):

- **quadruped:** 3/4 front-left (for 3D), plain side, front.
- **ground bird:** 3/4 front-left (for 3D), plain side, front; wings folded.
- **flier:** 3/4 front-left perched, wings folded (for 3D); side; wings spread from below (rig and flight check).
- **primate:** 3/4 front-left on all fours (for 3D), plain side, front; hands and feet flat on the ground.

**Search tip:** search by the exact name below plus "side" or "standing" (e.g. "Masai giraffe standing side"), and on iNaturalist pick the species page and filter photos to CC0 / CC BY.

**Source:** *stock* = expect to find usable stock photos; *stock, likely generate* = clean usable photos are probably scarce, so expect the generated fallback (§4). Both start with a stock search.

| Species | Skeleton | Size (shoulder, length) | Must show | Male and female? | Source |
|---|---|---|---|---|---|
| Lion | big cat | 1.2 m, 2.0 m | tawny coat, black tail tuft; male with a full mane darkening at the edges, female without | male (mane) and female | stock |
| Leopard | big cat | 0.65 m, 1.6 m | rosettes (rings, not solid spots) on a golden coat, long tail, stocky build, heavy head | one model | stock |
| Cheetah | big cat | 0.8 m, 1.25 m | solid round black spots, black tear lines from eye to mouth, small head, deep chest, long thin legs, ringed tail tip | one model | stock |
| Spotted hyena | dog type | 0.8 m, 1.4 m | back sloping down from high shoulders, round ears, dark spots on a sandy coat, short tail with a dark tuft | one model | stock |
| African wild dog | dog type | 0.7 m, 1.0 m | blotched black, tan and white coat (each dog different), big round ears, white tail tip | one model | stock |
| Eastern black rhino | rhino | 1.6 m, 3.3 m | two horns, pointed hooked upper lip, head carried high, grey skin, no neck hump | one model | stock |
| Common hippopotamus | hippo | 1.5 m, 3.4 m | barrel body on short legs, eyes, ears and nostrils on top of the head, pinkish skin round eyes and mouth | one model | stock |
| Masai giraffe | giraffe | 3.3 m, 4.7 m | Masai giraffe: jagged, leaf-shaped dark brown patches on cream, two ossicones, pale lower legs | one model | stock |
| Cape buffalo | buffalo | 1.5 m, 3.0 m | heavy horns curving down then up, joined in a boss on bulls; drooping fringed ears; dark coat | one model | stock |
| Western white-bearded wildebeest | horse type | 1.3 m, 2.2 m | white beard, slate-grey coat with darker bands on the neck and shoulders, black mane, cow-like horns on both sexes, long face | one model | stock |
| Plains zebra | horse type | 1.35 m, 2.3 m | broad black stripes reaching the belly and down the legs, upright striped mane, no shadow stripes | one model | stock |
| Topi | horse type | 1.2 m, 2.0 m | glossy red-brown coat with purple-black patches on the upper legs and face, ringed lyre horns | one model | stock, likely generate |
| Common eland | horse type | 1.6 m, 3.0 m | very large, tan with thin white vertical body stripes, dewlap, shoulder hump, tight spiral horns on both sexes | one model | stock |
| Coke's hartebeest | horse type | 1.25 m, 2.0 m | Coke's: pale fawn, very long narrow face, horns on a bony base like a bracket, back sloping to the rump | one model | stock, likely generate |
| Defassa waterbuck | antelope | 1.25 m, 2.1 m | Defassa: shaggy grey-brown coat, white throat bib, solid white rump patch; male with long, forward-curving ringed horns | bull (horns) and cow (no horns) | stock |
| Impala | antelope | 0.85 m, 1.3 m | red-brown back over paler flanks, white belly, black stripes on rump and tail, black tufts above the rear hooves; male with lyre horns | ram (horns) and ewe (no horns) | stock |
| Thomson's gazelle | antelope | 0.65 m, 1.0 m | small; bold black side stripe, white belly, short ringed horns, black tail | male and female (thinner, shorter horns) | stock |
| Grant's gazelle | antelope | 0.85 m, 1.4 m | larger and paler than Thomson's; white rump patch reaching above the tail; long horns; side stripe faint | male and female (thinner, shorter horns) | stock |
| Common warthog | warthog | 0.7 m, 1.3 m | warts on the face, curved tusks, bristly mane, thin tufted tail, grey skin, sparse hair | one model | stock |
| Kirk's dik-dik | antelope | 0.38 m, 0.65 m | tiny; big dark eyes with a white ring, long mobile snout, crest of hair on the head; male with short spike horns | male (horns) and female | stock |
| Klipspringer | antelope | 0.55 m, 0.9 m | stands on the tips of its hooves; thick grizzled olive coat; short spike horns on the male | male (horns) and female | stock, likely generate |
| Black-backed jackal | dog type | 0.45 m, 0.8 m | black saddle flecked with silver on the back, rufous flanks and legs, pointed ears, bushy black-tipped tail | one model | stock |
| Bat-eared fox | dog type | 0.35 m, 0.55 m | huge ears, black legs, dark face mask, grizzled grey body, bushy black-tipped tail | one model | stock, likely generate |
| Serval | big cat | 0.55 m, 0.8 m | long legs, small head, very big ears, spots and stripes on gold, short black-ringed tail | one model | stock |
| Caracal | big cat | 0.45 m, 0.9 m | plain tawny coat, long black ear tufts, black and white face markings, short tail | one model | stock, likely generate |
| Honey badger | honey badger | 0.28 m, 0.75 m | black lower body, grey-white back from crown to tail, low stocky build, long front claws | one model | stock, likely generate |
| Olive baboon | primate | 0.7 m, 0.8 m | olive-grey coat, dog-like muzzle, tail bent as if broken near the base; male with a mane | male (mane, larger) and female | stock |
| Vervet monkey | primate | 0.3 m, 0.5 m | grizzled grey body, black face with a white brow band, long tail | one model | stock |
| Martial eagle | flier | 0.8 m, 0.8 m | dark brown head and chest, white belly with small dark spots, short crest, yellow eyes, feathered legs | one model | stock |
| Secretarybird | ground bird | 1.3 m, 1.3 m | long legs with black feathered 'shorts', grey body, orange-red bare face, crest of long black quills, long central tail feathers | one model | stock |
| Kori bustard | ground bird | 1.2 m, 1.2 m | large; grey finely barred neck, small crest, pale belly, black and white chequer at the wing bend | one model | stock |
| Grey crowned crane | ground bird | 1.0 m, 1.0 m | golden bristly crown, white cheek patch topped with red, red throat wattle, grey body, white and gold in the wings | one model | stock |
| Southern ground hornbill | ground bird | 1.0 m, 1.0 m | black body, red bare skin on face and throat, heavy black bill with a casque | one model | stock, likely generate |
| Lilac-breasted roller | flier | 0.25 m, 0.37 m | lilac throat and breast, turquoise belly, greenish crown, brown back, long outer tail streamers | one model | stock |

Elephant and Nile crocodile are bought ready-made (doc 13 §8), so they need no pictures; their clips are below.

## 3. Footage for MoCapAnything

**What makes a clip usable:** side view or three-quarter, the whole animal in frame, a steady camera (tripod or a slow pan), at least 3 seconds of the move, 24 fps or more. Stock wildlife clips are often short and zoomed in, so collect several per move. Check the result on the rig by eye.

### Base clips per skeleton family

| Family | Clips | Footage to find |
|---|---|---|
| horse type | 20 | Wildlife video of zebra or wildebeest from the side, walking and galloping |
| antelope | 16 | Impala or gazelle video, side view, including leaps |
| big cat | 19 | Lion walking and lying video; cheetah sprint footage separately |
| dog type | 13 | Hyena or wild dog trotting, side view |
| primate | 10 | Baboon walking on all fours and sitting; hands need clean views |
| ground bird | 10 | Crane or bustard walking, side view, and take-off |
| flier | 8 | Eagle or roller take-off and landing; soaring can be procedural |
| elephant | 11 | Elephant walking side view, drinking, ears and trunk visible |
| giraffe | 9 | Giraffe pacing and galloping side view |
| hippo | 8 | Hippo walking on land at dusk; underwater walk can be procedural |
| rhino | 12 | Black rhino trotting and turning |
| buffalo | 11 | Buffalo herd walking and stampede |
| warthog | 9 | Warthog trotting with tail up |
| honey badger | 7 | Honey badger trotting and digging |
| crocodile | 9 | Crocodile high-walk and slide-in footage |

Everyday moves (walk, trot, graze, lie down), well covered by stock footage.

### Signature clips: stock (56)

- **Lion:** Roar, Mount
- **Cheetah:** Sprint
- **Spotted hyena:** Whoop, Giggle, Wallow
- **Nile crocodile:** SlideIn
- **African wild dog:** Greet
- **African bush elephant:** DustBath, MudWallow, Trumpet, Suckle
- **Masai giraffe:** SplayDrink, Necking
- **Cape buffalo:** Wallow
- **Western white-bearded wildebeest:** Buck, HeadToss, RiverLeap (hero: Crossing Day), SwimCross (hero: Crossing Day)
- **Plains zebra:** Bite, Bray, SwimCross (hero: Crossing Day), MutualGroom
- **Topi:** Butt
- **Common eland:** Jump, Butt
- **Defassa waterbuck:** WadeIn
- **Impala:** Leap, ScatterLeap, RutRoar
- **Thomson's gazelle:** Stot
- **Grant's gazelle:** Stot, HornSpar
- **Common warthog:** TailUpRun, KneelGraze, Root, Wallow
- **Kirk's dik-dik:** Zigzag, DungMark
- **Klipspringer:** RockHop
- **Black-backed jackal:** Mouse, Howl
- **Bat-eared fox:** Dig
- **Honey badger:** Dig, Threat
- **Olive baboon:** InfantRide
- **Vervet monkey:** Leap, AlarmCall
- **Secretarybird:** Stomp
- **Kori bustard:** PuffDisplay
- **Grey crowned crane:** Dance, Bow, Honk
- **Southern ground hornbill:** BoomCall, Probe
- **Lilac-breasted roller:** RollDisplay

### Signature clips: stock first, likely generate (26)

Rare moves, or rarely filmed with a clean view under a free licence. Search every source in §1 first. If nothing usable turns up, **generate the clip locally** (§4); if that fails the checks, **Animal Animator** or a procedural stand-in (doc 13 §15).

- **Lion:** CubCarry, DragKill
- **Leopard:** Climb, HaulKill, Descend
- **Cheetah:** TripKill
- **Spotted hyena:** DenEmerge
- **Nile crocodile:** DeathRoll, LungeFromWater
- **African wild dog:** Regurgitate, DenPlay
- **African bush elephant:** PushTree
- **Eastern black rhino:** HornSwipe, SprayUrine, DungKick
- **Common hippopotamus:** DungSpray, SpinFight
- **Cape buffalo:** MobLion
- **Western white-bearded wildebeest:** Calve
- **Common warthog:** ReverseIntoBurrow
- **Black-backed jackal:** DartIn
- **Serval:** HighPounce
- **Caracal:** BirdLeap
- **Honey badger:** RattleCharge
- **Martial eagle:** Stoop, Mantle

### Signature clips: additive layers, no footage (30)

Small motions (ears, tail, jaw, a pose on a mound or in a tree) made as an additive layer in the AnimBP on top of a base clip.

- **Leopard:** TreeRest
- **Cheetah:** MoundLookout, ChirpCall
- **Nile crocodile:** Gape
- **African wild dog:** Twitter
- **African bush elephant:** EarFlap, TrunkSwing, ShakeHead
- **Eastern black rhino:** Snort
- **Common hippopotamus:** Yawn, Submerge, Surface
- **Masai giraffe:** Ruminate, Ossicone
- **Cape buffalo:** Ruminate, NoseUp
- **Topi:** MoundStand
- **Common eland:** KneeClick
- **Coke's hartebeest:** MoundStand
- **Thomson's gazelle:** TailFlick
- **Kirk's dik-dik:** Whistle
- **Klipspringer:** TipToeStand
- **Bat-eared fox:** EarListen, DenRest
- **Serval:** Listen
- **Caracal:** EarTuftFlick
- **Olive baboon:** Yawn, SentinelSit
- **Secretarybird:** CrestRaise
- **Lilac-breasted roller:** PerchScan

## 4. Fallback: Open Generative AI (only where stock can't be found)

Shiv's app for this is **Open Generative AI** (open source, MIT), with **Wan** and **MiniMax** models. How to use it here:

- **Local mode only.** The app's default is cloud models through Muapi.ai, which takes credits and an account. That breaks two rules: no paid APIs, and nothing signed up for or bought. Use the desktop app's local generation instead.
- **Pictures:** the desktop app's local engine runs SDXL (and SD 1.5, Z-Image). Wan2GP (below) adds more image models.
- **Clips:** **Wan 2.2 image-to-video** (runs locally on his PC, Shiv 2026-12-20), through the app's local route. Start from the species' reference picture so the animal matches its model.
- **MiniMax** runs locally on his PC too (Shiv, 2026-12-20: "Both run locally"), so it's a second clip model next to Wan. Use whichever gives cleaner legs for the species; keep it in local mode.

| Job | In Open Generative AI | Runs where | Licence (game not sold) |
|---|---|---|---|
| Picture | SDXL (local engine) | His PC | Fine |
| Clip | Wan 2.2 image-to-video (Wan2GP) | His PC | Fine (Apache 2.0) |
| Clip | MiniMax | His PC | Fine (not sold) |

**Checks (generated pictures and clips get these wrong often):**
- **Picture prompt**: `full body photo of a single adult <species>, <must show>, standing, side-on three-quarter view, plain light grey background, soft even light, sharp focus, wildlife field guide plate`. Negative: `cropped, extra legs, extra horns, merged legs, blurry, text, watermark, people, vehicle`.
- **Check every generated picture** against the species' markings and the scale sheet: legs, horns, ears, markings.
- **Check every generated clip frame by frame** before MoCap: legs don't merge or swap, feet don't slide, the footfall order matches the behaviour sheet. Then check the motion on the rig by eye.
- **Mark generated files** in the credit list as generated, with the app, model and licence.

Sources: [Open Generative AI README](https://github.com/Anil-matcha/Open-Generative-AI) · [releases](https://github.com/anil-matcha/Open-Generative-AI/releases) (checked 2026-12-20).

## 5. Order of work on Shiv's PC

1. **Pictures for one test animal** (zebra: striped, easy to check) → TRELLIS → the Blender prep and rig (doc 13 §10). If the model is good, do the rest in batches by skeleton family.
2. **Footage for the base clips**, one family at a time, starting with horse type (zebra, wildebeest, the crossing).
3. **Signature clips**, the stock ones first; the hard ones last, with the generated fallback.
4. **Fill in the credit list** as files are used.

## 6. Zebra test run: what's been found

The first test animal (§5). Found and checked 2026-12-20: licence read on each item's page, view checked by eye on Commons thumbnails (Pexels and Pixabay clips by their page description: check the motion before MoCap). 14 picked or backup, 1 rejected. Logged in `mara/data/reference_credits.csv`, the credit list.

| Use | Status | Item | Author | Licence | Where |
|---|---|---|---|---|---|
| Picture: 3/4 front-left | Picked | [Zebra in the Serengeti (28596410006).jpg](https://commons.wikimedia.org/wiki/File:Zebra_in_the_Serengeti_(28596410006).jpg) | Richard Mortel | CC BY 2.0 | Serengeti, Tanzania |
| Picture: 3/4 front-left | Backup | [A Zebra in the Masai Mara.jpg](https://commons.wikimedia.org/wiki/File:A_Zebra_in_the_Masai_Mara.jpg) | Muntaka Chasant | CC BY-SA 4.0 | Masai Mara, Kenya |
| Picture: Plain side | Picked | [Zebra (37484142522).jpg](https://commons.wikimedia.org/wiki/File:Zebra_(37484142522).jpg) | Regina Hart | CC BY 2.0 | Masai Mara, Kenya |
| Picture: Plain side | Backup | [Equus quagga boehmi (male).jpg](https://commons.wikimedia.org/wiki/File:Equus_quagga_boehmi_(male).jpg) | Hans Hillewaert | CC BY-SA 3.0 | South Luangwa, Zambia |
| Picture: Front | Picked | [Zebra Standing in Tall Grass.jpg](https://commons.wikimedia.org/wiki/File:Zebra_Standing_in_Tall_Grass.jpg) | Eric Kilby | CC BY-SA 2.0 | Serengeti, Tanzania |
| Picture: Rear | Picked | [Zebra (23663258608).jpg](https://commons.wikimedia.org/wiki/File:Zebra_(23663258608).jpg) | Regina Hart | CC BY 2.0 | Masai Mara, Kenya |
| Picture: Head | Picked | [Portrait of a zebra (43858345424).jpg](https://commons.wikimedia.org/wiki/File:Portrait_of_a_zebra_(43858345424).jpg) | Kandukuru Nagarjun | CC BY 2.0 | Lake Nakuru, Kenya |
| Picture: Pose: mutual grooming | Picked | [Zebra (36722224683).jpg](https://commons.wikimedia.org/wiki/File:Zebra_(36722224683).jpg) | Regina Hart | CC BY 2.0 | Masai Mara, Kenya |
| Clip: Walk | Picked | [Two Zebras in Savannah](https://www.pexels.com/video/two-zebras-in-savannah-11025499/) | Roman Odintsov | Pexels License | not stated |
| Clip: Walk | Backup | [Zebras walking through green foliage](https://pixabay.com/videos/zebra-plains-zebra-animal-mammal-44236/) | NickyPe | Pixabay Content License | not stated |
| Clip: Gallop | Picked | [Zebras Running Around the Savanna](https://www.pexels.com/video/zebras-running-around-the-savanna-7421701/) | DoomFilms | Pexels License | not stated |
| Clip: Roll | Picked | [A Zebra Rolling on the Ground](https://www.pexels.com/video/a-zebra-rolling-on-the-ground-5146631/) | Taryn Elliott | Pexels License | not stated |
| Clip: Drink | Picked | [Plains Zebra coming to drink](https://commons.wikimedia.org/wiki/File:Plains_Zebra_(Equus_quagga_burchellii)_coming_to_drink_....webm) | Bernard Dupont | CC BY-SA 2.0 | Kruger, South Africa |
| Clip: Graze | Picked | [Zebras at Watering Hole in African Safari](https://www.pexels.com/video/zebras-at-watering-hole-in-african-safari-39120738/) | Magda Ehlers | Pexels License | not stated |
| Clip: Gallop (herd) | Rejected | [Zebra herd running across the African savanna](https://pixabay.com/videos/zebra-herd-running-african-savanna-365027/) | flutie8211 | Pixabay Content License | not stated |

**Clips still to find** (stock first, then generate): Idle, IdleLook, Trot, Canter, TurnL, TurnR, LieDown, LieIdle, StandUp, Alert, Bolt, Kick, Struggle, Dead, Bite, Bray, SwimCross, MutualGroom. Graze covers GrazeStep. The idle and alert clips can come from any of the clips above.

**Notes:** the 4 share-alike files (picture 3/4 front-left (backup), picture plain side (backup), picture front (picked), clip drink (picked)) are fine for a game that isn't sold; replace them first if that ever changes. Pexels and Pixabay need no credit, but they're logged anyway.

