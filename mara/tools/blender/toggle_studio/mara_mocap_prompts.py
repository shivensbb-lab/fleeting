"""mara_mocap_prompts.py - write a mocap-friendly video prompt for every animal move in DT_AnimClipSets.csv.

  python mara_mocap_prompts.py --csv mara/data/DT_AnimClipSets.csv --out mara_mocap_prompts.md [--json out.json]

The clip each prompt asks for is NOT a film shot: it is source footage for MoCapAnything V2 (quadrupeds,
birds) or a pose estimator, so every rule serves "can a tool read every joint of one body in every frame
from a camera that never moves". Rules (Toggle Studio / creature-mocap mocap-video-prompt, rewritten for
Mara animals):
  - start frame = a clean Blender render of OUR model in a neutral standing pose on a plain grey floor,
    side view for gaits, three-quarter view for actions; the prompt only anchors to it, never re-describes it
  - camera locked on a tripod, one continuous shot; one animal; whole body incl. tail with floor margin
  - one move written as ordered stages ending in a named held pose; real weight, hooves planted
  - no cinema: no depth of field, slow motion, grain, flare, motion blur; sound off
  - negatives written as positive facts (not every video model has a negative field); 16:9; 5 s
  - motion budget: subject 0-3 x duration factor (1.0 <=5 s, 1.3 <=10 s); ceiling 6
Order (Shiv's rule): Shiv's own footage or CC0/CC-BY wildlife clips first (the CSV's FootageForMoCap column);
only where no clean clip exists, a generated clip from Open Generative on Shiv's PC (local Wan or MiniMax, never
the Muapi cloud route). No cloud video generator without Shiv's yes. The same checklist decides whether a real
or generated clip is usable. The Chinese prompt is offered because the source skills say Chinese-trained video
models follow it best (untested by us); the English one is the mirror for review. Never switch language between
retries of one clip.
"""
import csv, json, argparse

GAIT_SIDE = {"Walk", "Trot", "Canter", "Gallop", "Pace", "Lope", "Run", "FastWalk", "BellyCrawl",
             "HighWalk", "GrazeStep", "Stalk", "Swim"}
ACTIONS = {"Graze", "Browse", "Drink", "LieDown", "StandUp", "Charge", "Pounce", "Kick", "Bolt",
           "Alert", "Peck", "TakeOff", "Land", "Lunge", "Roll", "Climb", "Threat", "Snarl", "Yawn", "Groom",
           "Sniff", "Wallow", "Crouch", "Feed", "Forage", "Preen", "Snap"}
SKIP = {"Idle", "IdleLook", "Dead", "Struggle", "Grapple", "TurnL", "TurnR", "LieIdle", "Sit", "LieSternal",
        "LieSide", "Sleep", "Perch", "LookAround", "Flap", "Glide", "Soar", "Bask", "Submerge", "Lie"}
# subject score for the motion budget
SCORE = {"Gallop": 3, "Run": 3, "Charge": 3, "Pounce": 3, "Bolt": 3, "Lunge": 3, "TakeOff": 3, "Kick": 3,
         "Roll": 3, "Climb": 3, "Canter": 2, "Trot": 2, "Lope": 2, "Pace": 2, "Walk": 2, "FastWalk": 2,
         "BellyCrawl": 2, "HighWalk": 2, "Stalk": 2, "Swim": 2, "GrazeStep": 2, "LieDown": 2, "StandUp": 2,
         "Land": 2, "Threat": 2, "Wallow": 2}
ANIMAL = {  # set -> (English subject, Chinese subject, legs/tail note)
    "horse_type": ("zebra", "斑马", "nose to tail tip"), "antelope": ("impala", "黑斑羚", "nose to tail"),
    "big_cat": ("lion", "狮子", "nose to tail tip"), "dog_type": ("spotted hyena", "斑鬣狗", "nose to tail"),
    "primate": ("olive baboon", "东非狒狒", "head to tail tip"), "ground_bird": ("secretarybird", "蛇鹫", "head to feet"),
    "flier": ("martial eagle", "猛雕", "beak to wing tips"), "elephant": ("African elephant", "非洲象", "trunk tip to tail"),
    "giraffe": ("Masai giraffe", "马赛长颈鹿", "head to hooves"), "hippo": ("hippo", "河马", "snout to tail"),
    "rhino": ("black rhino", "黑犀牛", "horn to tail"), "buffalo": ("Cape buffalo", "非洲水牛", "horns to tail"),
    "warthog": ("warthog", "疣猪", "snout to tail tip"), "honey_badger": ("honey badger", "蜜獾", "nose to tail"),
    "crocodile": ("Nile crocodile", "尼罗鳄", "snout to tail tip"),
}
EN = {  # clip -> (stage text, end pose, duration s)
    "Walk": ("begins to walk at a steady, even pace from left to right across the frame in a regular four-beat gait, head nodding with each step", "standing still right of centre, all feet on the floor", 5),
    "FastWalk": ("strides briskly from left to right, longer steps, head and trunk swinging with the stride", "standing still right of centre", 5),
    "Trot": ("breaks into an even trot from left to right, diagonal legs moving together, body level", "slowing to a stand right of centre", 5),
    "Canter": ("canters from left to right in a rolling three-beat rhythm", "slowing to a walk, then standing right of centre", 5),
    "Gallop": ("accelerates into a full gallop from left to right, legs gathering and extending, then slows", "standing right of centre, breathing hard", 5),
    "Pace": ("paces from left to right, both legs on one side moving together, neck swinging", "standing right of centre", 5),
    "Lope": ("lopes from left to right in an easy, rocking run", "standing right of centre", 5),
    "Run": ("runs from left to right at full speed, then slows", "standing right of centre", 5),
    "BellyCrawl": ("pushes forward from left to right on its belly, legs splayed, tail sweeping", "lying still right of centre", 5),
    "HighWalk": ("lifts its body off the floor and walks from left to right with legs under the body, tail held off the ground", "lowering its belly to the floor right of centre", 5),
    "GrazeStep": ("grazes with its head low, takes two slow steps forward, keeps grazing", "head low, all feet planted", 5),
    "Stalk": ("lowers its body and creeps from left to right, each paw placed slowly, eyes fixed ahead", "frozen in a low crouch right of centre", 5),
    "Swim": ("swims from left to right through still water, only the back and head above the surface", "floating still right of centre", 5),
    "Graze": ("lowers its head to the floor and crops grass in short pulls, lifts its head once to chew", "head low, grazing", 5),
    "Browse": ("raises its head and pulls leaves from a branch at head height, chews", "head raised, chewing", 5),
    "Drink": ("splays its front legs, lowers its head to a flat pool on the floor and drinks in steady laps", "head low at the water", 5),
    "LieDown": ("folds its front legs, lowers its chest, then its hindquarters, to the floor", "lying down, head up", 5),
    "StandUp": ("pushes up from lying, hindquarters first, then the front legs straighten", "standing square", 5),
    "Charge": ("drops its head and charges three strides toward the right side of the frame, then stops hard", "head low, front feet braced", 5),
    "Pounce": ("crouches, wiggles its hindquarters, and springs forward in one long leap", "landing on its front paws, body stretched", 5),
    "Kick": ("shifts its weight forward and kicks both hind legs back and up", "all four feet back on the floor", 5),
    "Bolt": ("startles and bolts from standing into a sprint to the right", "slowing to a stand at the right edge, whole body still in frame", 5),
    "Alert": ("lifts its head sharply, ears forward, freezes, then steps once", "standing alert, head high", 5),
    "Peck": ("lowers its head and pecks at the floor three times, stepping once between pecks", "standing, head low", 5),
    "TakeOff": ("crouches, beats its wings and lifts off the floor, rising out of the lower half of the frame", "climbing, whole bird still in frame", 5),
    "Land": ("glides in from the left, flares its wings and lands on both feet", "standing, wings folding", 5),
    "Lunge": ("lies still, then lunges forward and to the right with open jaws, snapping shut", "jaws closed, body still", 5),
    "Roll": ("lies down on its side and rolls onto its back, legs kicking in the air, then rolls back", "lying on its side", 5),
    "Climb": ("climbs a vertical post using hands and feet", "sitting at the top of the post", 5),
    "Threat": ("stares, raises its brows and yawns wide to show its teeth, then lunges a half step", "standing, mouth closed", 5),
    "Snarl": ("lowers its head, pulls back its lips and snarls", "head low, lips back", 5),
    "Yawn": ("opens its mouth in a slow, wide yawn, then closes it and licks its lips", "head level, mouth closed", 5),
    "Groom": ("licks its front paw and wipes it over its face twice", "sitting, paw down", 5),
    "Sniff": ("lowers its nose to the floor and sniffs along it, stepping slowly", "nose down", 5),
    "Wallow": ("lowers into a shallow mud pan on the floor and rolls onto its side", "lying in the mud", 5),
    "Crouch": ("drops into a low crouch, belly near the floor, tail flicking", "frozen in the crouch", 5),
    "Feed": ("lowers its head to a carcass shape on the floor and tears at it with strong pulls", "head low, feeding", 5),
    "Forage": ("sits and turns over small stones with one hand, picking at the ground", "sitting, hand to mouth", 5),
    "Preen": ("turns its head and runs its beak through the feathers of one wing", "standing, wing folded", 5),
    "Snap": ("swings its head sideways and snaps its jaws shut once, hard, then holds still", "jaws closed, head turned", 5),
}
ZH = {
    "Walk": "以稳定均匀的步速从画面左侧向右侧行走，四拍步态规律，每一步头部自然点动", "FastWalk": "从左向右快步行走，步幅加大",
    "Trot": "从左向右匀速小跑，对角腿同时移动，身体保持水平", "Canter": "从左向右三拍步态慢跑", "Gallop": "从左向右加速全速奔跑，四肢收拢再伸展，然后减速",
    "Pace": "从左向右同侧步行走，脖子摆动", "Lope": "从左向右轻松摇摆地跑", "Run": "从左向右全速奔跑，然后减速",
    "BellyCrawl": "腹部贴地从左向右推进，四肢外展，尾巴扫动", "HighWalk": "抬起身体离地，从左向右高姿行走，尾巴离地", "GrazeStep": "低头吃草，向前慢走两步，继续吃草",
    "Stalk": "压低身体从左向右潜行，每只爪子缓慢落地，目光向前", "Swim": "从左向右在平静的水中游动，只露出背部和头部",
    "Graze": "低头到地面短促地啃草，抬头咀嚼一次", "Browse": "抬头从头部高度的树枝上扯下叶子并咀嚼", "Drink": "张开前腿，低头到地面的平静水洼稳定地喝水",
    "LieDown": "弯曲前腿，先放低胸部，再放低后躯，卧到地面", "StandUp": "从卧姿起身，先抬后躯，再伸直前腿", "Charge": "低头向画面右侧冲刺三步，然后猛然停住",
    "Pounce": "伏低身体，摆动后躯，然后向前一跃", "Kick": "重心前移，双后腿向后上方踢出", "Bolt": "受惊后从站立突然向右冲刺",
    "Alert": "猛然抬头，耳朵向前，静止，然后迈出一步", "Peck": "低头在地面啄三次，每次之间迈一步", "TakeOff": "下蹲，拍动翅膀离地升起",
    "Land": "从左侧滑翔进入，张开翅膀减速，双脚落地", "Lunge": "静止趴卧，然后张嘴向右前方猛扑，合上嘴", "Roll": "侧卧后翻到背上，腿在空中蹬动，再翻回",
    "Climb": "用手脚攀爬一根竖直的柱子", "Threat": "瞪视，扬眉，张大嘴露出牙齿，然后向前半步", "Snarl": "低头，嘴唇后拉，咆哮",
    "Yawn": "缓慢张大嘴打哈欠，然后闭嘴舔唇", "Groom": "舔前爪并在脸上擦两次", "Sniff": "鼻子贴地沿着地面嗅，慢慢走动",
    "Wallow": "卧入地面上的浅泥坑并侧身翻滚", "Crouch": "伏成低姿，腹部贴近地面，尾巴抽动", "Feed": "低头撕扯地面上的猎物形体",
    "Forage": "坐着用一只手翻动小石头，在地上捡食", "Preen": "转头用喙梳理一侧翅膀的羽毛",
    "Snap": "向侧面甩头，猛地合上一次嘴，然后保持静止",
}

def tone(subject):
    pale = {"zebra", "impala", "Masai giraffe", "secretarybird", "warthog", "hippo", "Nile crocodile"}
    return ("mid grey", "中灰") if subject in pale else ("light grey", "浅灰")

def build(set_name, clip):
    en_subj, zh_subj, span = ANIMAL.get(set_name, (set_name.replace("_", " "), set_name, "head to tail"))
    stage, end, dur = EN[clip]
    view = "pure side view" if clip in GAIT_SIDE else "three-quarter front view"
    zh_view = "纯侧面视角" if clip in GAIT_SIDE else "四分之三正面视角"
    t_en, t_zh = tone(en_subj)
    subj = SCORE.get(clip, 1)
    budget = round(subj * (1.0 if dur <= 5 else 1.3), 1)
    en = (f"The camera is locked off on a tripod for the whole clip, one continuous shot, {view}. "
          f"Starting from the first frame, the same {en_subj} from the first frame {stage}, with real weight, "
          f"feet planted firmly on the floor. It ends {end}. Its whole body, {span}, stays inside the frame with "
          f"floor visible under it, alone in the plain {t_en} studio, soft even light. Same body and proportions "
          f"as the first frame; limbs crisp and sharp.")
    zh = (f"固定机位，三脚架锁定，全程一个连续镜头，{zh_view}。从首帧开始，首帧中的同一只{zh_subj}{ZH[clip]}，"
          f"动作有真实重量，脚步踩实地面。结尾停在一个清晰可辨的定格姿势。全身始终完整在画面内，脚下能看到地面，独自在纯{t_zh}摄影棚中，"
          f"柔和均匀的光。身体和比例与首帧一致，四肢清晰锐利。")
    start = (f"Blender render of our {en_subj} model standing square in its rest pose, {view}, full body {span}, "
             f"{'left of centre' if clip in GAIT_SIDE else 'centred'}, 16:9, plain {t_en} studio floor and sweep, "
             f"soft even light, nothing else in frame")
    route = "MoCapAnything V2 on our rig's skeleton" if set_name != "primate" else "MoCapAnything V2 (upright moves may use the retarget path, doc 20 §9)"
    return {"set": set_name, "clip": clip, "subject": en_subj, "view": view, "duration_s": dur,
            "motion_budget": budget, "start_frame": start, "prompt_zh_send": zh, "prompt_en_mirror": en,
            "settings": {"model": "Open Generative on Shiv's PC (local Wan or MiniMax), image-to-video", "duration": dur, "aspect_ratio": "16:9", "sound": "off"},
            "mocap_route": route}

REJECT = ["any part of the body (feet, tail, horns, trunk, wing tips) leaves the frame in any frame",
          "the camera moved, zoomed or reframed; a cut or jump in the background",
          "extra, missing or merged legs; a second animal appears",
          "the animal's proportions, head or markings drift from the first frame",
          "motion blur hides a joint; hooves or paws slide or float when planted",
          "the move finishes in the first second and the rest idles",
          "light or background colour changes during the clip"]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--csv", required=True); ap.add_argument("--out", required=True); ap.add_argument("--json")
    o = ap.parse_args()
    rows, footage = [], {}
    with open(o.csv, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            footage[r["Name"]] = r.get("FootageForMoCap", "")
            for clip in r["BaseClips"].split("|"):
                if clip in SKIP or clip not in EN: continue
                rows.append(build(r["Name"], clip))
    lines = ["# Mara mocap clip prompts", "",
             "Generated by mara_mocap_prompts.py from DT_AnimClipSets.csv (test_mara_mocap_prompts.py keeps it in step). "
             "Order: Shiv's own footage or CC0/CC-BY wildlife clips first (column FootageForMoCap); only where no clean clip "
             "exists, generate one with Open Generative on Shiv's PC (local Wan or MiniMax, never the Muapi cloud route). "
             "No cloud video generator or paid credit without Shiv's yes.", "",
             "Reject a clip (real or generated) if:"] + [f"- {x}" for x in REJECT] + [""]
    cur = None
    for r in rows:
        if r["set"] != cur:
            cur = r["set"]; lines += [f"## {cur} ({r['subject']})", f"Real footage to look for first: {footage.get(cur) or 'n/a'}", ""]
        lines += [f"### {r['clip']}  ({r['view']}, {r['duration_s']} s, budget {r['motion_budget']}/6, {r['mocap_route']})",
                  f"Start frame: {r['start_frame']}", "", "Send (Chinese):", "```text", r["prompt_zh_send"], "```",
                  "English mirror:", "```text", r["prompt_en_mirror"], "```", ""]
    open(o.out, "w", encoding="utf-8").write("\n".join(lines))
    if o.json: json.dump(rows, open(o.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"WROTE {o.out}: {len(rows)} clip prompts across {len(set(r['set'] for r in rows))} clip sets; "
          f"max budget {max(r['motion_budget'] for r in rows)}")

if __name__ == "__main__":
    main()
