"""Reference pictures and videos for the animal models and animations (doc 18), written from the data tables.

    python3 mara/sim/reference_plan.py      # rewrite docs/mara-reboot/18-reference-pictures-and-videos.md

Pictures feed the image-to-3D generator (TRELLIS first, Hunyuan3D 2.1 fallback: doc 13 §14) for the 34 species
that aren't bought ready-made. Videos feed MoCapAnything (doc 13 §15) for each skeleton family's base clips and
each species' signature clips (doc 15). Real footage comes first; generated video is only for moves that are hard
to find as footage we may use. test_reference_plan.py checks every species and clip is covered and the doc is fresh.
"""
import csv
import os
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(ROOT, "mara", "data")
DOC = os.path.join(ROOT, "docs", "mara-reboot", "18-reference-pictures-and-videos.md")

PRE_MADE = ("Elephant", "NileCrocodile")  # doc 13 §8: the only two bought ready-made

# What the picture must get right for each species (the prompt says it; the check looks for it). Field-guide
# features; check against a field guide before generating.
MUST_SHOW = OrderedDict([
    ("Lion", "tawny coat, black tail tuft; male with a full mane darkening at the edges, female without"),
    ("Leopard", "rosettes (rings, not solid spots) on a golden coat, long tail, stocky build, heavy head"),
    ("Cheetah", "solid round black spots, black tear lines from eye to mouth, small head, deep chest, long thin legs, "
                "ringed tail tip"),
    ("SpottedHyena", "back sloping down from high shoulders, round ears, dark spots on a sandy coat, short tail with "
                     "a dark tuft"),
    ("AfricanWildDog", "blotched black, tan and white coat (each dog different), big round ears, white tail tip"),
    ("BlackRhino", "two horns, pointed hooked upper lip, head carried high, grey skin, no neck hump"),
    ("Hippo", "barrel body on short legs, eyes, ears and nostrils on top of the head, pinkish skin round eyes and "
              "mouth"),
    ("Giraffe", "Masai giraffe: jagged, leaf-shaped dark brown patches on cream, two ossicones, pale lower legs"),
    ("Buffalo", "heavy horns curving down then up, joined in a boss on bulls; drooping fringed ears; dark coat"),
    ("Wildebeest", "white beard, slate-grey coat with darker bands on the neck and shoulders, black mane, cow-like "
                   "horns on both sexes, long face"),
    ("PlainsZebra", "broad black stripes reaching the belly and down the legs, upright striped mane, no shadow "
                    "stripes"),
    ("Topi", "glossy red-brown coat with purple-black patches on the upper legs and face, ringed lyre horns"),
    ("Eland", "very large, tan with thin white vertical body stripes, dewlap, shoulder hump, tight spiral horns on "
              "both sexes"),
    ("Hartebeest", "Coke's: pale fawn, very long narrow face, horns on a bony base like a bracket, back sloping to "
                   "the rump"),
    ("Waterbuck", "Defassa: shaggy grey-brown coat, white throat bib, solid white rump patch; male with long, "
                  "forward-curving ringed horns"),
    ("Impala", "red-brown back over paler flanks, white belly, black stripes on rump and tail, black tufts above the "
               "rear hooves; male with lyre horns"),
    ("ThomsonsGazelle", "small; bold black side stripe, white belly, short ringed horns, black tail"),
    ("GrantsGazelle", "larger and paler than Thomson's; white rump patch reaching above the tail; long horns; side "
                      "stripe faint"),
    ("Warthog", "warts on the face, curved tusks, bristly mane, thin tufted tail, grey skin, sparse hair"),
    ("KirksDikDik", "tiny; big dark eyes with a white ring, long mobile snout, crest of hair on the head; male with "
                    "short spike horns"),
    ("Klipspringer", "stands on the tips of its hooves; thick grizzled olive coat; short spike horns on the male"),
    ("BlackBackedJackal", "black saddle flecked with silver on the back, rufous flanks and legs, pointed ears, bushy "
                          "black-tipped tail"),
    ("BatEaredFox", "huge ears, black legs, dark face mask, grizzled grey body, bushy black-tipped tail"),
    ("Serval", "long legs, small head, very big ears, spots and stripes on gold, short black-ringed tail"),
    ("Caracal", "plain tawny coat, long black ear tufts, black and white face markings, short tail"),
    ("HoneyBadger", "black lower body, grey-white back from crown to tail, low stocky build, long front claws"),
    ("OliveBaboon", "olive-grey coat, dog-like muzzle, tail bent as if broken near the base; male with a mane"),
    ("VervetMonkey", "grizzled grey body, black face with a white brow band, long tail"),
    ("MartialEagle", "dark brown head and chest, white belly with small dark spots, short crest, yellow eyes, "
                     "feathered legs"),
    ("Secretarybird", "long legs with black feathered 'shorts', grey body, orange-red bare face, crest of long black "
                      "quills, long central tail feathers"),
    ("KoriBustard", "large; grey finely barred neck, small crest, pale belly, black and white chequer at the wing "
                    "bend"),
    ("GreyCrownedCrane", "golden bristly crown, white cheek patch topped with red, red throat wattle, grey body, white "
                         "and gold in the wings"),
    ("GroundHornbill", "black body, red bare skin on face and throat, heavy black bill with a casque"),
    ("LilacBreastedRoller", "lilac throat and breast, turquoise belly, greenish crown, brown back, long outer tail "
                            "streamers"),
])

# Species that need two models or textures because the sexes look different.
VARIANTS = {
    "Lion": "male (mane) and female",
    "Impala": "ram (horns) and ewe (no horns)",
    "Waterbuck": "bull (horns) and cow (no horns)",
    "KirksDikDik": "male (horns) and female",
    "Klipspringer": "male (horns) and female",
    "OliveBaboon": "male (mane, larger) and female",
    "ThomsonsGazelle": "male and female (thinner, shorter horns)",
    "GrantsGazelle": "male and female (thinner, shorter horns)",
}

# Views per body plan. The first is the one image-to-3D gets; the others go to multiview input where the generator
# takes it, and to Blender for projecting colour and checking proportions.
VIEWS = {
    "quadruped": "3/4 front-left (generator), plain side, front",
    "ground_bird": "3/4 front-left (generator), plain side, front; wings folded",
    "flier": "3/4 front-left perched, wings folded (generator); side; wings spread from below (rig and flight check)",
    "primate": "3/4 front-left on all fours (generator), plain side, front; hands and feet flat on the ground",
}

# Signature clips: where the motion comes from.
#   Film: real footage we may use (Shiv's own, CC0/CC-BY, or licensed); common enough to find with a clean view.
#   Generate: rare or hard to find as usable footage; generate video from the species' reference picture.
#   Additive: a small motion (ears, tail, jaw, a pose on a mound) made as an additive layer in the AnimBP, no MoCap.
GENERATE = {
    "Climb", "Descend", "HaulKill", "DragKill", "CubCarry", "TripKill", "DeathRoll", "LungeFromWater", "SpinFight",
    "Regurgitate", "DenEmerge", "DenPlay", "ReverseIntoBurrow", "Calve", "RattleCharge", "MobLion", "BirdLeap",
    "HighPounce", "Stoop", "Mantle", "HornSwipe", "DungKick", "DungSpray", "SprayUrine", "PushTree", "DartIn",
}
ADDITIVE = {
    "EarFlap", "TrunkSwing", "TailFlick", "EarListen", "EarTuftFlick", "CrestRaise", "Ruminate", "Snort", "Whistle",
    "Twitter", "ChirpCall", "KneeClick", "Ossicone", "Yawn", "Gape", "PerchScan", "Listen", "NoseUp", "Submerge",
    "Surface", "TipToeStand", "SentinelSit", "DenRest", "MoundStand", "MoundLookout", "TreeRest", "ShakeHead",
}
HERO = {"RiverLeap", "SwimCross"}  # Crossing Day: real footage first, licensed if need be (doc 13 §15)


def clip_source(clip):
    if clip in GENERATE:
        return "Generate"
    if clip in ADDITIVE:
        return "Additive"
    return "Film"


def read(name):
    with open(os.path.join(DATA, name), newline="") as f:
        return list(csv.DictReader(f))


def body_plan(family):
    if family in ("ground_bird", "flier", "primate"):
        return family
    return "quadruped"


def render():
    beh = read("DT_SpeciesBehaviour.csv")
    fauna = {r["Name"]: r for r in read("DT_Fauna.csv")}
    sets = read("DT_AnimClipSets.csv")
    gen = [r for r in beh if r["Name"] not in PRE_MADE]
    clips = [(r["Name"], c) for r in beh for c in r["SpecialClips"].split("|")]
    by_src = {s: [(n, c) for n, c in clips if clip_source(c) == s] for s in ("Film", "Generate", "Additive")}

    def cname(n):
        return fauna[n]["CommonName"]

    out = []
    w = out.append
    w("# 18: Reference pictures and videos for the animals")
    w("")
    w("What to feed the generators so every animal model and clip starts from the right picture. **Pictures**: one "
      "set per species for image-to-3D (TRELLIS first, Hunyuan3D 2.1 fallback; doc 13 §14). **Videos**: for "
      "MoCapAnything (doc 13 §15), real footage first, generated only where footage we may use is hard to find.")
    w("")
    w("Written by `mara/sim/reference_plan.py` from `DT_SpeciesBehaviour`, `DT_AnimClipSets` and `DT_Fauna`; "
      "`test_reference_plan.py` checks that every species and clip is covered and that this doc is up to date.")
    w("")
    w(f"**In numbers:** {len(gen)} species need pictures ({len(VARIANTS)} of them twice, male and female); "
      f"{len(sets)} skeleton families need base-clip footage; {len(clips)} signature clips: "
      f"{len(by_src['Film'])} from real footage, {len(by_src['Generate'])} from generated video, "
      f"{len(by_src['Additive'])} as small additive layers.")
    w("")
    w("## 1. Tools (free, commercial use allowed, local on Shiv's PC)")
    w("")
    w("| Job | Tool | Licence | On the RTX 5070 Ti (16 GB) |")
    w("|---|---|---|---|")
    w("| Pictures | **SDXL 1.0** in ComfyUI | CreativeML Open RAIL++-M: commercial use allowed, with its use "
      "rules | Runs comfortably |")
    w("| Pictures (alternative) | **FLUX.1 [schnell]** in ComfyUI | Apache 2.0 | Runs with fp8 weights (to check) |")
    w("| Not allowed | FLUX.1 [dev] | Non-commercial licence | Don't use: MARA may be sold |")
    w("| Keeping proportions | ControlNet (depth or canny) from a grey stand-in posed in Blender at the "
      "species' size (doc 17 scale sheet) | Check each ControlNet model's licence | Runs |")
    w("| Clean background | **BiRefNet** | MIT | Runs |")
    w("| Generated video | **Wan 2.2** (or 2.1), image-to-video from the species' reference picture | Apache 2.0 "
      "| The 5B model with ComfyUI's offloading should fit 16 GB; to verify on his card |")
    w("")
    w("Rules:")
    w("- **No paid image or video APIs** (CLAUDE.md). Everything runs in ComfyUI on Shiv's PC.")
    w("- **Fine-tunes and LoRAs from model sites carry their own licences**: use one only if it allows commercial "
      "use. When unsure, use the base model.")
    w("- **No real photos as img2img input** unless they're Shiv's own or CC0/CC-BY (credited).")
    w("- **Every picture is checked before it goes to 3D**: right number of legs, horns, ears and toes, and the "
      "species' markings below. Generated animals often get these wrong.")
    w("")
    w("## 2. Reference pictures for image-to-3D")
    w("")
    w("**The same for every species:**")
    w("- **One adult, whole body**, filling about 80% of a square 1024 px frame, nothing cropped.")
    w("- **Standing square and neutral:** all four legs apart and visible (no leg hiding another), head level, "
      "mouth closed, tail clear of the body.")
    w("- **Plain light-grey background, soft even light, no hard shadows.** Light baked into the colours has to be "
      "taken out later (the prep's de-lighting step), so start with as little as possible.")
    w("- **Long lens** (little perspective) so proportions read true; check them against the scale sheet.")
    w("- **Daylight colours, no motion blur, no props, no other animals.**")
    w("")
    w("**Views by body plan** (the first goes to the generator; the rest to multiview input where it's supported, and "
      "to Blender for colour projection and checks):")
    w("")
    for k, v in VIEWS.items():
        w(f"- **{k.replace('_', ' ')}:** {v}.")
    w("")
    w("**Prompt pattern** (SDXL): `full body photo of a single adult <species>, <must show>, standing, side-on "
      "three-quarter view, plain light grey studio background, soft even light, sharp focus, wildlife field guide "
      "plate`. Negative: `cropped, extra legs, extra horns, merged legs, blurry, text, watermark, people, vehicle`.")
    w("")
    w("| Species | Skeleton | Size (shoulder, length) | Must show | Male and female? |")
    w("|---|---|---|---|---|")
    for r in gen:
        n = r["Name"]
        w(f"| {cname(n)} | {r['Family'].replace('_', ' ')} | {r['ShoulderHeight_m']} m, {r['BodyLength_m']} m | "
          f"{MUST_SHOW[n]} | {VARIANTS.get(n, 'one model')} |")
    w("")
    w("Elephant and Nile crocodile are bought ready-made (doc 13 §8), so they need no pictures; their clips are "
      "below.")
    w("")
    w("## 3. Videos for MoCapAnything")
    w("")
    w("**Order of preference:** Shiv's own video, then CC0/CC-BY clips (Wikimedia Commons, credited), then licensed "
      "footage, then generated video. No YouTube rips (doc 13 §15). Generated video is a last resort: its legs and "
      "footfalls can be wrong, so every generated clip is checked frame by frame before MoCap (legs don't merge or "
      "swap, feet don't slide, the gait's footfall order matches the behaviour sheet) and the motion is checked by "
      "eye on the rig after.")
    w("")
    w("**What makes a clip usable:** side view or 3/4, the whole animal in frame, a steady camera, at least 3 "
      "seconds of the move, 24 fps or more.")
    w("")
    w("### Base clips per skeleton family (real footage)")
    w("")
    w("| Family | Clips | Footage to find |")
    w("|---|---|---|")
    for s in sets:
        w(f"| {s['Name'].replace('_', ' ')} | {len(s['BaseClips'].split('|'))} | {s['FootageForMoCap']} |")
    w("")
    w("These are everyday moves (walk, trot, graze, lie down) that are easy to film, so none is planned as generated.")
    w("")
    w(f"### Signature clips: generate ({len(by_src['Generate'])})")
    w("")
    w("Rare or hard to find as footage we may use with a clean view. Generate from the species' reference picture "
      "(image-to-video) so the animal matches its model; describe the move from the behaviour sheet (doc 15).")
    w("")
    for n, c in by_src["Generate"]:
        w(f"- **{cname(n)}:** {c}")
    w("")
    w(f"### Signature clips: real footage ({len(by_src['Film'])})")
    w("")
    w("Common enough on film. Generate only if no usable footage turns up.")
    w("")
    for n in [r["Name"] for r in beh]:
        cs = [c for m, c in by_src["Film"] if m == n]
        if cs:
            w(f"- **{cname(n)}:** " + ", ".join(c + (" (hero: Crossing Day)" if c in HERO else "") for c in cs))
    w("")
    w(f"### Signature clips: additive layers, no MoCap ({len(by_src['Additive'])})")
    w("")
    w("Small motions (ears, tail, jaw, a pose on a mound or in a tree) made as an additive layer in the AnimBP on top "
      "of a base clip.")
    w("")
    for n in [r["Name"] for r in beh]:
        cs = [c for m, c in by_src["Additive"] if m == n]
        if cs:
            w(f"- **{cname(n)}:** " + ", ".join(cs))
    w("")
    w("## 4. Order of work on Shiv's PC")
    w("")
    w("1. **Pictures for one test animal** (zebra: striped, easy to check) → TRELLIS → the Blender prep and rig "
      "(doc 13 §10). If the model is good, do the rest in batches by skeleton family.")
    w("2. **Footage for the base clips**, one family at a time, starting with horse type (zebra, wildebeest, the "
      "crossing).")
    w("3. **Generated video** only for the clips in §3 that still have no footage, hero moments last.")
    w("4. **Keep a credit list** of every CC-BY clip used (title, author, link), for the game's credits.")
    w("")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    with open(DOC, "w") as f:
        f.write(render())
    print("wrote", DOC)
