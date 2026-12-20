# 18: Reference pictures and videos for the animals

What to feed the generators so every animal model and clip starts from the right picture. **Pictures**: one set per species for image-to-3D (TRELLIS first, Hunyuan3D 2.1 fallback; doc 13 §14). **Videos**: for MoCapAnything (doc 13 §15), real footage first, generated only where footage we may use is hard to find.

Written by `mara/sim/reference_plan.py` from `DT_SpeciesBehaviour`, `DT_AnimClipSets` and `DT_Fauna`; `test_reference_plan.py` checks that every species and clip is covered and that this doc is up to date.

**In numbers:** 34 species need pictures (8 of them twice, male and female); 15 skeleton families need base-clip footage; 112 signature clips: 56 from real footage, 26 from generated video, 30 as small additive layers.

## 1. Tools (free, commercial use allowed, local on Shiv's PC)

| Job | Tool | Licence | On the RTX 5070 Ti (16 GB) |
|---|---|---|---|
| Pictures | **SDXL 1.0** in ComfyUI | CreativeML Open RAIL++-M: commercial use allowed, with its use rules | Runs comfortably |
| Pictures (alternative) | **FLUX.1 [schnell]** in ComfyUI | Apache 2.0 | Runs with fp8 weights (to check) |
| Not allowed | FLUX.1 [dev] | Non-commercial licence | Don't use: MARA may be sold |
| Keeping proportions | ControlNet (depth or canny) from a grey stand-in posed in Blender at the species' size (doc 17 scale sheet) | Check each ControlNet model's licence | Runs |
| Clean background | **BiRefNet** | MIT | Runs |
| Generated video | **Wan 2.2** (or 2.1), image-to-video from the species' reference picture | Apache 2.0 | The 5B model with ComfyUI's offloading should fit 16 GB; to verify on his card |

Rules:
- **No paid image or video APIs** (CLAUDE.md). Everything runs in ComfyUI on Shiv's PC.
- **Fine-tunes and LoRAs from model sites carry their own licences**: use one only if it allows commercial use. When unsure, use the base model.
- **No real photos as img2img input** unless they're Shiv's own or CC0/CC-BY (credited).
- **Every picture is checked before it goes to 3D**: right number of legs, horns, ears and toes, and the species' markings below. Generated animals often get these wrong.

## 2. Reference pictures for image-to-3D

**The same for every species:**
- **One adult, whole body**, filling about 80% of a square 1024 px frame, nothing cropped.
- **Standing square and neutral:** all four legs apart and visible (no leg hiding another), head level, mouth closed, tail clear of the body.
- **Plain light-grey background, soft even light, no hard shadows.** Light baked into the colours has to be taken out later (the prep's de-lighting step), so start with as little as possible.
- **Long lens** (little perspective) so proportions read true; check them against the scale sheet.
- **Daylight colours, no motion blur, no props, no other animals.**

**Views by body plan** (the first goes to the generator; the rest to multiview input where it's supported, and to Blender for colour projection and checks):

- **quadruped:** 3/4 front-left (generator), plain side, front.
- **ground bird:** 3/4 front-left (generator), plain side, front; wings folded.
- **flier:** 3/4 front-left perched, wings folded (generator); side; wings spread from below (rig and flight check).
- **primate:** 3/4 front-left on all fours (generator), plain side, front; hands and feet flat on the ground.

**Prompt pattern** (SDXL): `full body photo of a single adult <species>, <must show>, standing, side-on three-quarter view, plain light grey studio background, soft even light, sharp focus, wildlife field guide plate`. Negative: `cropped, extra legs, extra horns, merged legs, blurry, text, watermark, people, vehicle`.

| Species | Skeleton | Size (shoulder, length) | Must show | Male and female? |
|---|---|---|---|---|
| Lion | big cat | 1.2 m, 2.0 m | tawny coat, black tail tuft; male with a full mane darkening at the edges, female without | male (mane) and female |
| Leopard | big cat | 0.65 m, 1.6 m | rosettes (rings, not solid spots) on a golden coat, long tail, stocky build, heavy head | one model |
| Cheetah | big cat | 0.8 m, 1.25 m | solid round black spots, black tear lines from eye to mouth, small head, deep chest, long thin legs, ringed tail tip | one model |
| Spotted hyena | dog type | 0.8 m, 1.4 m | back sloping down from high shoulders, round ears, dark spots on a sandy coat, short tail with a dark tuft | one model |
| African wild dog | dog type | 0.7 m, 1.0 m | blotched black, tan and white coat (each dog different), big round ears, white tail tip | one model |
| Eastern black rhino | rhino | 1.6 m, 3.3 m | two horns, pointed hooked upper lip, head carried high, grey skin, no neck hump | one model |
| Common hippopotamus | hippo | 1.5 m, 4.0 m | barrel body on short legs, eyes, ears and nostrils on top of the head, pinkish skin round eyes and mouth | one model |
| Masai giraffe | giraffe | 3.3 m, 4.7 m | Masai giraffe: jagged, leaf-shaped dark brown patches on cream, two ossicones, pale lower legs | one model |
| Cape buffalo | buffalo | 1.5 m, 3.0 m | heavy horns curving down then up, joined in a boss on bulls; drooping fringed ears; dark coat | one model |
| Western white-bearded wildebeest | horse type | 1.3 m, 2.2 m | white beard, slate-grey coat with darker bands on the neck and shoulders, black mane, cow-like horns on both sexes, long face | one model |
| Plains zebra | horse type | 1.35 m, 2.3 m | broad black stripes reaching the belly and down the legs, upright striped mane, no shadow stripes | one model |
| Topi | horse type | 1.2 m, 2.0 m | glossy red-brown coat with purple-black patches on the upper legs and face, ringed lyre horns | one model |
| Common eland | horse type | 1.6 m, 3.0 m | very large, tan with thin white vertical body stripes, dewlap, shoulder hump, tight spiral horns on both sexes | one model |
| Coke's hartebeest | horse type | 1.25 m, 2.0 m | Coke's: pale fawn, very long narrow face, horns on a bony base like a bracket, back sloping to the rump | one model |
| Defassa waterbuck | antelope | 1.25 m, 2.1 m | Defassa: shaggy grey-brown coat, white throat bib, solid white rump patch; male with long, forward-curving ringed horns | bull (horns) and cow (no horns) |
| Impala | antelope | 0.85 m, 1.3 m | red-brown back over paler flanks, white belly, black stripes on rump and tail, black tufts above the rear hooves; male with lyre horns | ram (horns) and ewe (no horns) |
| Thomson's gazelle | antelope | 0.65 m, 1.0 m | small; bold black side stripe, white belly, short ringed horns, black tail | male and female (thinner, shorter horns) |
| Grant's gazelle | antelope | 0.85 m, 1.4 m | larger and paler than Thomson's; white rump patch reaching above the tail; long horns; side stripe faint | male and female (thinner, shorter horns) |
| Common warthog | warthog | 0.7 m, 1.3 m | warts on the face, curved tusks, bristly mane, thin tufted tail, grey skin, sparse hair | one model |
| Kirk's dik-dik | antelope | 0.38 m, 0.65 m | tiny; big dark eyes with a white ring, long mobile snout, crest of hair on the head; male with short spike horns | male (horns) and female |
| Klipspringer | antelope | 0.55 m, 0.9 m | stands on the tips of its hooves; thick grizzled olive coat; short spike horns on the male | male (horns) and female |
| Black-backed jackal | dog type | 0.45 m, 0.8 m | black saddle flecked with silver on the back, rufous flanks and legs, pointed ears, bushy black-tipped tail | one model |
| Bat-eared fox | dog type | 0.35 m, 0.55 m | huge ears, black legs, dark face mask, grizzled grey body, bushy black-tipped tail | one model |
| Serval | big cat | 0.55 m, 0.8 m | long legs, small head, very big ears, spots and stripes on gold, short black-ringed tail | one model |
| Caracal | big cat | 0.45 m, 0.9 m | plain tawny coat, long black ear tufts, black and white face markings, short tail | one model |
| Honey badger | honey badger | 0.28 m, 0.75 m | black lower body, grey-white back from crown to tail, low stocky build, long front claws | one model |
| Olive baboon | primate | 0.7 m, 0.8 m | olive-grey coat, dog-like muzzle, tail bent as if broken near the base; male with a mane | male (mane, larger) and female |
| Vervet monkey | primate | 0.3 m, 0.5 m | grizzled grey body, black face with a white brow band, long tail | one model |
| Martial eagle | flier | 0.8 m, 0.8 m | dark brown head and chest, white belly with small dark spots, short crest, yellow eyes, feathered legs | one model |
| Secretarybird | ground bird | 1.3 m, 1.3 m | long legs with black feathered 'shorts', grey body, orange-red bare face, crest of long black quills, long central tail feathers | one model |
| Kori bustard | ground bird | 1.2 m, 1.2 m | large; grey finely barred neck, small crest, pale belly, black and white chequer at the wing bend | one model |
| Grey crowned crane | ground bird | 1.0 m, 1.0 m | golden bristly crown, white cheek patch topped with red, red throat wattle, grey body, white and gold in the wings | one model |
| Southern ground hornbill | ground bird | 1.0 m, 1.0 m | black body, red bare skin on face and throat, heavy black bill with a casque | one model |
| Lilac-breasted roller | flier | 0.25 m, 0.37 m | lilac throat and breast, turquoise belly, greenish crown, brown back, long outer tail streamers | one model |

Elephant and Nile crocodile are bought ready-made (doc 13 §8), so they need no pictures; their clips are below.

## 3. Videos for MoCapAnything

**Order of preference:** Shiv's own video, then CC0/CC-BY clips (Wikimedia Commons, credited), then licensed footage, then generated video. No YouTube rips (doc 13 §15). Generated video is a last resort: its legs and footfalls can be wrong, so every generated clip is checked frame by frame before MoCap (legs don't merge or swap, feet don't slide, the gait's footfall order matches the behaviour sheet) and the motion is checked by eye on the rig after.

**What makes a clip usable:** side view or 3/4, the whole animal in frame, a steady camera, at least 3 seconds of the move, 24 fps or more.

### Base clips per skeleton family (real footage)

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

These are everyday moves (walk, trot, graze, lie down) that are easy to film, so none is planned as generated.

### Signature clips: generate (26)

Rare or hard to find as footage we may use with a clean view. Generate from the species' reference picture (image-to-video) so the animal matches its model; describe the move from the behaviour sheet (doc 15).

- **Lion:** CubCarry
- **Lion:** DragKill
- **Leopard:** Climb
- **Leopard:** HaulKill
- **Leopard:** Descend
- **Cheetah:** TripKill
- **Spotted hyena:** DenEmerge
- **Nile crocodile:** DeathRoll
- **Nile crocodile:** LungeFromWater
- **African wild dog:** Regurgitate
- **African wild dog:** DenPlay
- **African bush elephant:** PushTree
- **Eastern black rhino:** HornSwipe
- **Eastern black rhino:** SprayUrine
- **Eastern black rhino:** DungKick
- **Common hippopotamus:** DungSpray
- **Common hippopotamus:** SpinFight
- **Cape buffalo:** MobLion
- **Western white-bearded wildebeest:** Calve
- **Common warthog:** ReverseIntoBurrow
- **Black-backed jackal:** DartIn
- **Serval:** HighPounce
- **Caracal:** BirdLeap
- **Honey badger:** RattleCharge
- **Martial eagle:** Stoop
- **Martial eagle:** Mantle

### Signature clips: real footage (56)

Common enough on film. Generate only if no usable footage turns up.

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

### Signature clips: additive layers, no MoCap (30)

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

## 4. Order of work on Shiv's PC

1. **Pictures for one test animal** (zebra: striped, easy to check) → TRELLIS → the Blender prep and rig (doc 13 §10). If the model is good, do the rest in batches by skeleton family.
2. **Footage for the base clips**, one family at a time, starting with horse type (zebra, wildebeest, the crossing).
3. **Generated video** only for the clips in §3 that still have no footage, hero moments last.
4. **Keep a credit list** of every CC-BY clip used (title, author, link), for the game's credits.

