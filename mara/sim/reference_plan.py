"""Reference pictures and footage for the animal models and animations (doc 18), written from the data tables.

    python3 mara/sim/reference_plan.py      # rewrite docs/mara-reboot/18-reference-pictures-and-footage.md

Shiv's calls (2026-12-20): free stock pictures and footage first; only where stock can't be found, generate locally
on his PC with Open Generative AI (Wan, MiniMax). He isn't selling the game, so non-commercial licences are fine (that
changes if he ever sells it). Pictures feed the image-to-3D generator (TRELLIS first, Hunyuan3D 2.1
fallback: doc 13 §14) for all 36 species (none is a ready-made download: doc 13 §0). Footage feeds MoCapAnything (doc 13 §15) for
each skeleton family's base clips and each species' signature clips (doc 15). test_reference_plan.py checks every
species and clip is covered and the doc is fresh.
"""
import csv
import os
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(ROOT, "mara", "data")
DOC = os.path.join(ROOT, "docs", "mara-reboot", "18-reference-pictures-and-footage.md")


# What the picture must get right for each species (the prompt says it; the check looks for it). Field-guide
# features; check against a field guide before choosing pictures.
MUST_SHOW = OrderedDict([
    ("Lion", "tawny coat, black tail tuft; male with a full mane darkening at the edges, female without"),
    ("Leopard", "rosettes (rings, not solid spots) on a golden coat, long tail, stocky build, heavy head"),
    ("Cheetah", "solid round black spots, black tear lines from eye to mouth, small head, deep chest, long thin legs, "
                "ringed tail tip"),
    ("SpottedHyena", "back sloping down from high shoulders, round ears, dark spots on a sandy coat, short tail with "
                     "a dark tuft"),
    ("NileCrocodile", "long tapering snout with teeth showing when shut, rows of raised scutes along the back, double "
     "crest on the tail merging into one, bronze-olive back with darker bands, pale belly, splayed legs"),
    ("AfricanWildDog", "blotched black, tan and white coat (each dog different), big round ears, white tail tip"),
    ("Elephant", "African savanna elephant: huge ears shaped like Africa, two finger-like tips on the trunk, tusks, "
     "dipped (saddle) back, wrinkled grey skin, thin tail with a wiry tuft; trunk hanging clear of the legs"),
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

# Views per body plan. The first is the one image-to-3D gets; the others go to Blender for projecting colour and
# checking proportions.
VIEWS = {
    "quadruped": "3/4 front-left (for 3D), plain side, front",
    "ground_bird": "3/4 front-left (for 3D), plain side, front; wings folded",
    "flier": "3/4 front-left perched, wings folded (for 3D); side; wings spread from below (rig and flight check)",
    "primate": "3/4 front-left on all fours (for 3D), plain side, front; hands and feet flat on the ground",
}

# Signature clips: where the motion comes from.
#   Film: common on free stock footage with a clean view.
#   Hard: rare on free stock; search every source, then generate locally (Wan image-to-video), then Animal Animator.
#   Additive: a small motion (ears, tail, jaw, a pose on a mound) made as an additive layer in the AnimBP, no MoCap.
HARD = {
    "Climb", "Descend", "HaulKill", "DragKill", "CubCarry", "TripKill", "DeathRoll", "LungeFromWater", "SpinFight",
    "Regurgitate", "DenEmerge", "DenPlay", "ReverseIntoBurrow", "Calve", "RattleCharge", "MobLion", "BirdLeap",
    "HighPounce", "Stoop", "Mantle", "HornSwipe", "DungKick", "DungSpray", "SprayUrine", "PushTree", "DartIn",
}
ADDITIVE = {
    "EarFlap", "TrunkSwing", "TailFlick", "EarListen", "EarTuftFlick", "CrestRaise", "Ruminate", "Snort", "Whistle",
    "Twitter", "ChirpCall", "KneeClick", "Ossicone", "Yawn", "Gape", "PerchScan", "Listen", "NoseUp", "Submerge",
    "Surface", "TipToeStand", "SentinelSit", "DenRest", "MoundStand", "MoundLookout", "TreeRest", "ShakeHead",
}
# Species whose clean, usable photos are likely scarce (a guess to check while searching): expect the
# generated-picture fallback for these.
SCARCE_PICTURES = {"Topi", "Hartebeest", "Klipspringer", "Caracal", "BatEaredFox", "HoneyBadger", "GroundHornbill"}

HERO = {"RiverLeap", "SwimCross"}  # Crossing Day: real footage first, licensed if need be (doc 13 §15)


def clip_source(clip):
    if clip in HARD:
        return "Hard"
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


SOURCES = [
    # (source, what, licence, how to use it)
    ("Shiv's own photos and video", "pictures, footage", "his own", "the best source: any safari trip or zoo visit "
     "counts"),
    ("Pexels", "pictures, footage", "Pexels License: free, no credit needed, may be modified",
     "can't resell the files as they are; fine as model and motion reference"),
    ("Pixabay", "pictures, footage", "Pixabay Content License: free, no credit needed, may be modified", "same; skip anything marked AI-generated"),
    ("Unsplash", "pictures", "Unsplash License: free, no credit needed", "pictures only"),
    ("Wikimedia Commons", "pictures, footage", "per file: CC0, public domain, CC BY or CC BY-NC",
     "credit CC BY / BY-NC files; skip ND and, where you can, SA (see rules)"),
    ("iNaturalist", "pictures", "per photo: CC0, CC BY or CC BY-NC (the site's default)",
     "the biggest pool; good for exact subspecies (Masai giraffe, Coke's hartebeest); filter by licence"),
    ("Flickr", "pictures, some video", "per file: filter to Creative Commons, then check the file",
     "credit CC files"),
]


def render():
    beh = read("DT_SpeciesBehaviour.csv")
    fauna = {r["Name"]: r for r in read("DT_Fauna.csv")}
    sets = read("DT_AnimClipSets.csv")
    gen = beh
    clips = [(r["Name"], c) for r in beh for c in r["SpecialClips"].split("|")]
    by_src = {s: [(n, c) for n, c in clips if clip_source(c) == s] for s in ("Film", "Hard", "Additive")}
    credits = read("reference_credits.csv")

    def cname(n):
        return fauna[n]["CommonName"]

    out = []
    w = out.append
    w("# 18: Reference pictures and footage for the animals")
    w("")
    w("What to feed the 3D generator and the animator so every animal starts from the right picture and the right "
      "motion. **Shiv's calls (2026-12-20): free stock pictures and footage first. Only where stock can't be found, "
      "generate** the picture or clip on his PC with **Open Generative AI** (Wan, MiniMax; §4).")
    w("")
    w("**Licences:** Shiv isn't selling MARA, so non-commercial (NC) licences are fine for pictures, footage and "
      "models. **If he ever sells it, or earns from it, re-check every file and model in the credit list first:** "
      "NC files and NC models would then have to be replaced.")
    w("")
    w("- **Pictures** go to image-to-3D: TRELLIS first, Hunyuan3D 2.1 if TRELLIS won't run (doc 13 §14).")
    w("- **Footage** goes to MoCapAnything (doc 13 §15).")
    w("")
    w("Written by `mara/sim/reference_plan.py` from `DT_SpeciesBehaviour`, `DT_AnimClipSets` and `DT_Fauna`; "
      "`test_reference_plan.py` checks that every species and clip is covered and that this doc is up to date.")
    w("")
    w(f"**In numbers:** {len(gen)} species need pictures ({len(VARIANTS)} of them twice, male and female); "
      f"{len(sets)} skeleton families need base-clip footage; {len(clips)} signature clips: "
      f"{len(by_src['Film'])} common on stock footage, {len(by_src['Hard'])} hard to find (expect the generated "
      f"fallback), {len(by_src['Additive'])} small additive layers that need no footage. Pictures: expect the "
      f"generated fallback for {len(SCARCE_PICTURES)} species.")
    w("")
    w("## 1. Where to look (free)")
    w("")
    w("| Source | For | Licence | Notes |")
    w("|---|---|---|---|")
    for src, what, lic, note in SOURCES:
        w(f"| {src} | {what} | {lic} | {note} |")
    w("")
    w("Rules:")
    w("- **Check the licence on each file, not just the site.** Sites that mix licences (Commons, iNaturalist, "
      "Flickr) need a per-file check.")
    w("- **Fine for a game that isn't sold:** CC0, public domain, CC BY, CC BY-NC, and the Pexels, Pixabay and "
      "Unsplash licences.")
    w("- **Not allowed:** no-derivatives (ND: a model or motion made from it is a derivative), unclear licences, "
      "\"editorial use only\", YouTube or other rips, and AI-generated stock (ours is generated only as the "
      "fallback, so we know where it came from).")
    w("- **Share-alike (SA) only if nothing else works:** a model or motion made from it may have to be shared under "
      "the same licence.")
    w("- **Keep a credit list**: file, author, licence and link for every file used, even where no credit is "
      "required. It's the proof the file was allowed, and the CC BY ones go in the game's credits.")
    w("- **Nothing is bought.** Paid stock footage is out unless Shiv decides otherwise.")
    w("- The 3D generator and MoCapAnything only read a file to make our model or motion; nothing is trained on "
      "it.")
    w("")
    w("## 2. Pictures for image-to-3D")
    w("")
    w("**What makes a good picture** (real photos are rarely perfect, so pick the closest):")
    w("- **One adult, whole body**, nothing cut off, no other animal overlapping it.")
    w("- **Standing, near side-on to three-quarter**, all four legs visible and apart, head level, mouth closed.")
    w("- **Soft light**, overcast or open shade: hard sun bakes shadows into the colours that the prep then has to "
      "take out.")
    w("- **Sharp, high resolution** (at least 1500 px along the animal), no motion blur, no heavy grass hiding the "
      "feet.")
    w("- **Cut it out** with BiRefNet (MIT, local) onto plain grey before the 3D generator.")
    w("- **Check the markings below** and the proportions against the scale sheet (doc 17 §4).")
    w("")
    w("**Views by body plan** (the first goes to the 3D generator; the rest help Blender with colour and checks):")
    w("")
    for k, v in VIEWS.items():
        w(f"- **{k.replace('_', ' ')}:** {v}.")
    w("")
    w("**Search tip:** search by the exact name below plus \"side\" or \"standing\" (e.g. \"Masai giraffe "
      "standing side\"), and on iNaturalist pick the species page and filter photos to CC0 / CC BY.")
    w("")
    w("**Source:** *stock* = expect to find usable stock photos; *stock, likely generate* = clean usable photos are "
      "probably scarce, so expect the generated fallback (§4). Both start with a stock search.")
    w("")
    w("| Species | Skeleton | Size (shoulder, length) | Must show | Male and female? | Source |")
    w("|---|---|---|---|---|---|")
    for r in gen:
        n = r["Name"]
        w(f"| {cname(n)} | {r['Family'].replace('_', ' ')} | {r['ShoulderHeight_m']} m, {r['BodyLength_m']} m | "
          f"{MUST_SHOW[n]} | {VARIANTS.get(n, 'one model')} | "
          f"{'stock, likely generate' if n in SCARCE_PICTURES else 'stock'} |")
    w("")
    w("Every species is in this table, the elephant and Nile crocodile included: none is a ready-made download "
      "(doc 13 §0).")
    w("")
    w("## 3. Footage for MoCapAnything")
    w("")
    w("**What makes a clip usable:** side view or three-quarter, the whole animal in frame, a steady camera (tripod "
      "or a slow pan), at least 3 seconds of the move, 24 fps or more. Stock wildlife clips are often short and "
      "zoomed in, so collect several per move. Check the result on the rig by eye.")
    w("")
    w("### Base clips per skeleton family")
    w("")
    w("| Family | Clips | Footage to find |")
    w("|---|---|---|")
    for s in sets:
        w(f"| {s['Name'].replace('_', ' ')} | {len(s['BaseClips'].split('|'))} | {s['FootageForMoCap']} |")
    w("")
    w("Everyday moves (walk, trot, graze, lie down), well covered by stock footage.")
    w("")
    w(f"### Signature clips: stock ({len(by_src['Film'])})")
    w("")
    for n in [r["Name"] for r in beh]:
        cs = [c for m, c in by_src["Film"] if m == n]
        if cs:
            w(f"- **{cname(n)}:** " + ", ".join(c + (" (hero: Crossing Day)" if c in HERO else "") for c in cs))
    w("")
    w(f"### Signature clips: stock first, likely generate ({len(by_src['Hard'])})")
    w("")
    w("Rare moves, or rarely filmed with a clean view under a free licence. Search every source in §1 first. If "
      "nothing usable turns up, **generate the clip locally** (§4); if that fails the checks, **Animal Animator** or "
      "a procedural stand-in (doc 13 §15).")
    w("")
    for n in [r["Name"] for r in beh]:
        cs = [c for m, c in by_src["Hard"] if m == n]
        if cs:
            w(f"- **{cname(n)}:** " + ", ".join(cs))
    w("")
    w(f"### Signature clips: additive layers, no footage ({len(by_src['Additive'])})")
    w("")
    w("Small motions (ears, tail, jaw, a pose on a mound or in a tree) made as an additive layer in the AnimBP on top "
      "of a base clip.")
    w("")
    for n in [r["Name"] for r in beh]:
        cs = [c for m, c in by_src["Additive"] if m == n]
        if cs:
            w(f"- **{cname(n)}:** " + ", ".join(cs))
    w("")
    w("## 4. Fallback: Open Generative AI (only where stock can't be found)")
    w("")
    w("Shiv's app for this is **Open Generative AI** (open source, MIT), with **MiniMax** and **Wan**; both run "
      "locally on his PC (Shiv, 2026-12-20).")
    w("")
    w("- **Who runs it: Claude on Shiv's PC.** It already knows how to drive Open Generative there, so it **checks "
      "its memory first** for the steps (Shiv: \"Claude alr knows how to use them say use memory\"). No new setup "
      "steps are written here.")
    w("- **Local only, never the cloud route.** The app can also send jobs to Muapi.ai, which costs credits and needs "
      "an account: no paid APIs, nothing signed up for or bought.")
    w("- **Clips start from the species' reference picture** so the animal matches its model. Try MiniMax and Wan "
      "on the same picture and keep whichever gives cleaner legs.")
    w("")
    w("| Job | In Open Generative AI | Runs where | Licence (game not sold) |")
    w("|---|---|---|---|")
    w("| Picture | the image model Claude uses there (from memory) | His PC | Fine (not sold) |")
    w("| Clip | MiniMax or Wan image-to-video | His PC | Fine (not sold) |")
    w("")
    w("**Checks (generated pictures and clips get these wrong often):**")
    w("- **Picture prompt**: `full body photo of a single adult <species>, <must show>, standing, side-on "
      "three-quarter view, plain light grey background, soft even light, sharp focus, wildlife field guide plate`. "
      "Negative: `cropped, extra legs, extra horns, merged legs, blurry, text, watermark, people, vehicle`.")
    w("- **Check every generated picture** against the species' markings and the scale sheet: legs, horns, ears, "
      "markings.")
    w("- **Check every generated clip frame by frame** before MoCap: legs don't merge or swap, feet don't slide, "
      "the footfall order matches the behaviour sheet. Then check the motion on the rig by eye.")
    w("- **Mark generated files** in the credit list as generated, with the app, model and licence.")
    w("")
    w("Sources: [Open Generative AI README](https://github.com/Anil-matcha/Open-Generative-AI) · "
      "[releases](https://github.com/anil-matcha/Open-Generative-AI/releases) (checked 2026-12-20).")
    w("")
    w("## 5. Order of work on Shiv's PC")
    w("")
    w("1. **Pictures for one test animal** (zebra: striped, easy to check) → TRELLIS → the Blender prep and rig "
      "(doc 13 §10). If the model is good, do the rest in batches by skeleton family.")
    w("2. **Footage for the base clips**, one family at a time, starting with horse type (zebra, wildebeest, the "
      "crossing).")
    w("3. **Signature clips**, the stock ones first; the hard ones last, with the generated fallback.")
    w("4. **Fill in the credit list** as files are used.")
    w("")
    w("**Quality bar (Shiv, 2026-12-20):** every Blender model is ultra-realistic and every Blender render uses "
      "Cycles. The references here feed that: the sculpt, the projected textures and the fur are checked against "
      "these photos in a Cycles turntable. The full standard is in doc 17 §8.")
    w("")
    w("## 6. Stock found so far")
    w("")
    w("Found and checked 2026-12-20: licence read on each item's page (Commons through its API), views checked by "
      "eye on thumbnails for pictures; clips go by their page description, so watch each before MoCap. **Candidate** "
      "means the licence is fine but the content still needs a look. Everything is logged in "
      "`mara/data/reference_credits.csv`, the credit list.")
    w("")
    all_sa = []
    for sp, label in (("PlainsZebra", "Plains zebra (the test animal, §5)"), ("Lion", "Lion"),
                      ("Wildebeest", "Wildebeest"), ("Elephant", "Elephant")):
        rows = [c for c in credits if c["Species"] == sp]
        picked = [c for c in rows if c["Status"] in ("Picked", "Backup")]
        w(f"### {label}")
        w("")
        w("| Use | Status | Item | Author | Licence | Where |")
        w("|---|---|---|---|---|---|")
        for c in rows:
            w(f"| {c['Kind']}: {c['Use']} | {c['Status']} | [{c['Title']}]({c['URL']}) | {c['Author']} | "
              f"{c['Licence']} | {c['Location']} |")
        w("")
        covered = {c["Use"].split(" ")[0].split(":")[0] for c in picked if c["Kind"] == "Clip"}
        fam = next(r for r in beh if r["Name"] == sp)
        base = next(r for r in sets if r["Name"] == fam["Family"])["BaseClips"].split("|")
        need = [c for c in base + fam["SpecialClips"].split("|") if c not in covered]
        need = list(dict.fromkeys(n for n in need if not (n == "GrazeStep" and "Graze" in covered)))
        cand = sorted({c["Use"] for c in rows if c["Status"] == "Candidate" and c["Kind"] == "Clip"})
        w(f"**Clips with no picked stock yet:** {', '.join(need)}. " +
          (f"Candidates to watch first: {', '.join(cand)}. " if cand else "") +
          "Whatever is still missing after that is **made with Open Generative on Shiv's PC (§4, local only)** "
          "and logged as generated.")
        w("")
        all_sa += [f"{label.split(' (')[0].lower()} {c['Kind'].lower()} {c['Use'].lower()}"
                   for c in picked if "-SA" in c["Licence"]]
    w("**Pexels leads not yet checked** (Pexels blocks automated reads, so open these in a browser and log them if "
      "the licence and motion are right): zebra 11760740 (herd running from water: Bolt, Canter) and 6168935 "
      "(drone, running); lion 40581226, 13061900, 31525128, 37551601; wildebeest 40083338, 30026175, 26832320, "
      "31833459; elephant 30418797, 11760785, 11760786, 11760787, 35023064. Address: `pexels.com/video/<number>/`.")
    w("")
    w(f"**Notes:** the {len(all_sa)} share-alike files picked are fine for a game that isn't sold; replace them first "
      "if that ever changes. Pexels and Pixabay need no credit, but they're logged anyway.")
    w("")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    with open(DOC, "w") as f:
        f.write(render())
    print("wrote", DOC)
