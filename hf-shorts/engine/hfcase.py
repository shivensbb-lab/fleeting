"""Shared HyperFrames engine for Under7minutes cold-case shorts (1080x1920, 30 fps).
A case file calls init(...) with its narration folder, palette and verdict cards, defines its own
hook/ex1/ex2/ex3 scene builders with the helpers here, then calls write(here, builders).
Timing comes from <case>/voice/cues.json and <case>/out/voice/words.json; sound effects in the
score (mix.py) sit on events.json: stamps, wipes at each cue start, verdict pops at v5 + 0.6 + 0.9k.
"""
import json, math, os, re

C = {}; S = {}; T0 = {}; CUES = []; WORDS = {}; DUR = 0.0; EV = []; K = {}
BASE_CSS = ''

def init(src, palette, case_no, question, cards, iris_at=(700, 450), question_hi=None, cap_size=44):
    """src: cold-cases/<case>; palette keys ink ink2 paper cream brass blue red; cards: 3 x (letter, name, sub)"""
    global DUR, CUES, BASE_CSS
    d = json.load(open(os.path.join(src, 'voice', 'cues.json'))); DUR = d['dur']; CUES[:] = d['cues']
    T0.clear(); T0.update({c['id']: c['t0'] for c in CUES})
    WORDS.clear(); WORDS.update(json.load(open(os.path.join(src, 'out', 'voice', 'words.json'))))
    EV[:] = json.load(open(os.path.join(src, 'events.json')))['ev']
    C.clear(); C.update(palette)
    S.clear(); S.update({
        'hook':    (0.0, T0['v2']),
        'ex1':     (T0['v2'], T0['v3']),
        'ex2':     (T0['v3'], T0['v4']),
        'ex3':     (T0['v4'], T0['v5'] + 0.4),     # stays under the verdict's iris
        'verdict': (T0['v5'], T0['v6']),
        'end':     (T0['v6'], DUR),
    })
    K.clear(); K.update(cap_size=cap_size, case_no=case_no, question=question, cards=cards, iris_at=iris_at, question_hi=question_hi or {})
    BASE_CSS = base_css()

def W(cue, word, k=0):
    """absolute start time of the k-th word in cue matching `word` (prefix, case-insensitive)"""
    hits = [w for w in WORDS[cue] if w[0].lower().strip(',.?!').startswith(word.lower())]
    return round(T0[cue] + max(hits[k][1], 0), 3)

def stamps(kind='stamp'):
    """times of the score's stamp hits, in order (the visuals slam on these)"""
    return sorted(e['t'] for e in EV if e['type'] == kind)

def gear_path(n, r, depth, cx=0, cy=0):
    """closed outline of an n-tooth gear with pitch radius r, centred on cx,cy (absolute coordinates)"""
    ro, ri = r + depth * .5, r - depth * .5; p = 2 * math.pi / n; pts = []
    for i in range(n):
        a = i * p
        for da, rr in ((-.30, ri), (-.17, ro), (.17, ro), (.30, ri)):
            ang = a + da * p
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    return 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z'

def gear(gid, cx, cy, n, m=9.0, fill=None, hole=None, stroke=None):
    """gear drawn in absolute coordinates (no parent transforms), so GSAP svgOrigin 'cx cy' is exact"""
    r = m * n / 2; fill = fill or C['brass']; hole = hole or C['paper']; stroke = stroke or C['ink']
    win = ''.join(f'<circle cx="{cx + r*.47*math.cos(k*2*math.pi/5):.1f}" cy="{cy + r*.47*math.sin(k*2*math.pi/5):.1f}" r="{r*.17:.1f}" fill="{hole}" stroke="{stroke}" stroke-width="5"/>' for k in range(5))
    return (f'<g id="{gid}-pop"><g id="{gid}">'
            f'<path d="{gear_path(n, r, m*1.15, cx, cy)}" fill="{fill}" stroke="{stroke}" stroke-width="6" stroke-linejoin="round"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r*.74:.1f}" fill="none" stroke="{stroke}" stroke-width="4" opacity=".55"/>{win}'
            f'<circle cx="{cx}" cy="{cy}" r="{r*.16:.1f}" fill="{stroke}"/><circle cx="{cx}" cy="{cy}" r="{r*.06:.1f}" fill="{hole}"/>'
            f'</g></g>'), r

def mesh(n1, n2, phi_deg, th1):
    """rotation of gear 2 (n2 teeth, sitting at angle phi from gear 1) when gear 1 is at th1 degrees"""
    return phi_deg + 180 - 180 / n2 - (n1 / n2) * (th1 - phi_deg)

def base_css():
    return f"""
#root {{ position:absolute; inset:0; overflow:hidden; font-family:'Archivo Black', sans-serif; }}
.bg {{ position:absolute; inset:0; }}
.paper {{ background:{C['paper']};
  background-image: radial-gradient(rgba(18,50,56,.10) 1.6px, transparent 1.8px); background-size: 14px 14px; }}
.inkbg {{ background:{C['ink']};
  background-image: radial-gradient(rgba(251,247,234,.07) 1.6px, transparent 1.8px); background-size: 14px 14px; }}
.mono {{ font-family:'JetBrains Mono', monospace; font-weight:700; letter-spacing:.08em; }}
.tag {{ position:absolute; left:120px; top:300px; font-size:30px; color:{C['ink']}; }}
.head {{ position:absolute; left:120px; width:768px; line-height:.95; color:{C['ink']}; text-transform:uppercase; }}
.head .w {{ display:inline-block; }}
.numeral {{ position:absolute; font-size:520px; line-height:1; color:transparent;
  -webkit-text-stroke: 5px {C['brass']};
  background-image: radial-gradient({C['brass']} 3px, transparent 3.4px); background-size: 16px 16px;
  -webkit-background-clip: text; background-clip: text; opacity:.55; }}
.stamp {{ position:absolute; padding:14px 30px 10px; border:9px solid {C['red']}; border-radius:14px; color:{C['red']};
  font-size:64px; line-height:1; letter-spacing:.02em; white-space:nowrap; mix-blend-mode:multiply; }}
.stamp.light {{ mix-blend-mode:normal; }}
svg {{ position:absolute; left:0; top:0; overflow:visible; }}
"""

def words_html(text, cls='w', hi=None, prefix='w'):
    """split text into word spans; words listed in `hi` get the accent colour"""
    out = []
    for i, w in enumerate(text.split(' ')):
        style = f' style="color:{hi[w]}"' if hi and w in hi else ''
        out.append(f'<span class="{cls}" id="{prefix}{i}"{style}>{w}</span>')
    return ' '.join(out)

def scene(sid, body, script, css=''):
    t0, t1 = S[sid]
    return f"""<template>
  <style>{BASE_CSS}{css}</style>
  <div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const D = {t1 - t0:.3f};
{script}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""

def L(sid, t):  # absolute -> scene-local seconds
    return round(t - S[sid][0], 3)

# shared JS helpers, inlined per scene
JS = """
    const wordsIn = (sel, at, gap = 0.08) => tl.fromTo(sel, { opacity: 0, filter: 'blur(8px)' },
      { opacity: 1, filter: 'blur(0px)', duration: 0.16, ease: 'power4.out', stagger: gap }, at);
    const wordsOut = (sel, at, gap = 0.04) => tl.to(sel, { opacity: 0, filter: 'blur(8px)', duration: 0.14, ease: 'power3.in', stagger: gap }, at);
    const slam = (sel, at, rot = -8) => {
      tl.fromTo(sel, { opacity: 0, scale: 2.3, rotation: rot - 6 }, { opacity: 1, scale: 1, rotation: rot, duration: 0.2, ease: 'power4.in' }, at - 0.2);
    };
    const shake = (sel, at, amp = 14) => tl.fromTo(sel, { x: 0, y: 0 }, { keyframes: [
      { x: amp, y: -amp * .6, duration: .035 }, { x: -amp * .8, y: amp * .5, duration: .035 },
      { x: amp * .45, y: -amp * .3, duration: .04 }, { x: 0, y: 0, duration: .05 }], ease: 'none' }, at);
    const spin = (sel, from, to, origin) => tl.fromTo(sel, { rotation: from, svgOrigin: origin }, { rotation: to, svgOrigin: origin, duration: D, ease: 'none' }, 0);
"""

# ---------------------------------------------------------------- hook (frame 0 is the thumbnail)

def build_verdict():
    sid = 'verdict'
    # card landings sit on the score's three verdict pops (verdict + 0.6 + k * 0.9)
    tcard = [0.6, 1.5, 2.4]
    cards = [(l, nm, sub, col) for (l, nm, sub), col in zip(K['cards'], (C['red'], C['blue'], C['brass']))]
    ix, iy = K['iris_at']
    card_html = ''.join(f"""
      <div class="card" id="vd-c{i}" style="top:{560 + i * 180}px">
        <div class="let" style="background:{col}">{l}</div>
        <div><div class="nm">{nm}</div><div class="mono sub">{sub}</div></div></div>""" for i, (l, nm, sub, col) in enumerate(cards))
    css = f"""
    .card {{ position:absolute; left:120px; width:768px; height:150px; display:flex; align-items:center; gap:28px;
      background:{C['cream']}; border:6px solid {C['ink']}; border-radius:22px; box-shadow: 10px 10px 0 {C['ink']}; padding:0 24px; }}
    .let {{ flex:none; width:96px; height:96px; border-radius:16px; color:{C['cream']}; font-size:70px; line-height:96px; text-align:center; }}
    .nm {{ font-size:54px; color:{C['ink']}; text-transform:uppercase; line-height:1; }}
    .sub {{ font-size:28px; letter-spacing:.02em; color:{C['ink2']}; margin-top:10px; }}"""
    body = f"""
    <div id="vd-iris" style="position:absolute;inset:0">
      <div class="bg paper"></div>
      <div class="tag mono" id="vd-tag">THE SUSPECTS</div>
      <div class="head" id="vd-head" style="top:350px;font-size:112px">{words_html(K['question'], prefix='vd-w', hi={w: C['red'] for w in K['question_hi']})}</div>
      {card_html}
    </div>"""
    script = JS + f"""
    // iris opens from exhibit 3's stamp onto the suspects
    tl.fromTo('#vd-iris', {{ clipPath: 'circle(0% at {ix}px {iy}px)' }}, {{ clipPath: 'circle(150% at {ix}px {iy}px)', duration: 0.34, ease: 'power3.in' }}, 0);
    tl.fromTo('#vd-tag', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, 0.2);
    wordsIn('#vd-head .w', 0.18, 0.09);
""" + ''.join(f"""    tl.fromTo('#vd-c{i}', {{ opacity: 0, x: 140, filter: 'blur(10px)' }}, {{ opacity: 1, x: 0, filter: 'blur(0px)', duration: 0.5, ease: 'expo.out' }}, {t - 0.08:.3f});
""" for i, t in enumerate(tcard)) + """    // blur swap on the same paper stage into the end card
    tl.to('#vd-head .w, #vd-tag', { opacity: 0, filter: 'blur(8px)', duration: 0.14, ease: 'power3.in', stagger: 0.03 }, D - 0.22);
    tl.to('#vd-c0, #vd-c1, #vd-c2', { opacity: 0, filter: 'blur(8px)', duration: 0.16, ease: 'power3.in', stagger: 0.04 }, D - 0.24);
"""
    return scene(sid, body, script, css)

# ---------------------------------------------------------------- end card
def build_end():
    sid = 'end'; D = S[sid][1] - S[sid][0]
    tb = L(sid, stamps('bigstamp')[0])
    css = f"""
    .chip {{ display:inline-block; width:120px; height:120px; border-radius:20px; color:{C['cream']}; font-size:84px; line-height:120px; text-align:center; margin:0 14px; box-shadow: 8px 8px 0 {C['ink']}; }}"""
    body = f"""
    <div class="bg paper"></div>
    <div id="en-cam" style="position:absolute;inset:0">
      <div class="tag mono" id="en-tag">{K['case_no']}</div>
      <div class="head" id="en-head" style="top:360px;font-size:112px">{words_html('Case still open', prefix='en-w', hi={'open': C['red']})}</div>
      <div class="stamp" id="en-stamp" style="left:170px;top:720px;font-size:84px;border-width:12px">CASE OPEN</div>
      <div class="mono" id="en-cta" style="position:absolute;left:120px;width:768px;top:900px;text-align:center;font-size:44px;color:{C['ink']}">YOUR VERDICT? COMMENT</div>
      <div id="en-chips" style="position:absolute;left:120px;width:768px;top:975px;text-align:center">
        <span class="chip" id="en-a" style="background:{C['red']}">A</span><span class="chip" id="en-b" style="background:{C['blue']}">B</span><span class="chip" id="en-c" style="background:{C['brass']};color:{C['ink']}">C</span></div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#en-tag', {{ opacity: 0, filter: 'blur(8px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.13 }}, 0.02);
    wordsIn('#en-head .w', 0.04, 0.09);
    slam('#en-stamp', {tb:.3f}, -7); shake('#en-cam', {tb:.3f}, 18);
    tl.fromTo('#en-cta', {{ opacity: 0, filter: 'blur(8px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.18, ease: 'power4.out' }}, {L(sid, W('v6', 'verdict')) - 0.1:.3f});
    tl.fromTo('#en-a, #en-b, #en-c', {{ opacity: 0, scale: 0.4, y: 40 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.45, ease: 'back.out(1.8)', stagger: 0.12 }}, {L(sid, W('v6', 'verdict')) + 0.25:.3f});
"""
    return scene(sid, body, script, css)

# ---------------------------------------------------------------- captions (one host, one group per line)
def build_caps():
    groups = []; script = []
    for i, c in enumerate(CUES):
        t0 = c['t0']; t1 = CUES[i + 1]['t0'] if i + 1 < len(CUES) else DUR
        parts = re.split(r'(\*[^*]+\*)', c['text']); words = []
        for p in parts:
            hi = p.startswith('*')
            for w in p.strip('*').split():
                if words and not any(ch.isalnum() for ch in w):   # a lone '.' after a *highlight* sticks to the word before it
                    words[-1] = (words[-1][0] + w, words[-1][1])
                else:
                    words.append((w, hi))
        spans = ' '.join(f'<span class="cw" style="{"color:" + C["brass"] if h else ""}">{w}</span>' for w, h in words)
        groups.append(f'<div class="cap clip" id="cap{i}" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" data-track-index="0"><div class="pill" id="cap{i}-p">{spans}</div></div>')
        script.append(f"    tl.fromTo('#cap{i} .cw', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.13, ease: 'power4.out', stagger: 0.067 }}, {t0 + 0.02:.3f});")
        script.append(f"    tl.to('#cap{i}-p', {{ opacity: 0, filter: 'blur(6px)', duration: 0.13, ease: 'power3.in' }}, {t1 - 0.15:.3f});")
    css = f"""
    #root {{ position:absolute; inset:0; font-family:'Archivo Black', sans-serif; }}
    .cap {{ position:absolute; left:120px; width:768px; top:1110px; text-align:center; }}
    .pill {{ display:inline-block; background:rgba(18,50,56,.94); color:{C['cream']}; font-size:{K['cap_size']}px; line-height:1.18; padding:14px 26px 16px; border-radius:18px; text-transform:uppercase; }}
    .cw {{ display:inline-block; }}"""
    return f"""<template>
  <style>{css}</style>
  <div id="root" data-composition-id="caps" data-width="1080" data-height="1920">
    {chr(10).join('    ' + g for g in groups)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(script)}
    window.__timelines["caps"] = tl;
  </script>
</template>
"""

def build_index():
    hosts = []
    for z, (sid, (t0, t1)) in enumerate(S.items(), start=1):
        hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" data-track-index="{1 if z % 2 else 2}" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:{z}"></div>')
    hosts.append(f'      <div id="caps" data-composition-id="caps" data-composition-src="compositions/caps.html" data-start="0" data-duration="{DUR:.3f}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:20"></div>')
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {C['paper']}; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="1080" data-height="1920" data-fps="30" data-motion-blur="on">
{chr(10).join(hosts)}
      <audio id="mix" class="clip" src="assets/mix.wav" data-start="0" data-duration="{DUR:.3f}" data-track-index="4" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""

def write(here, builders):
    """builders: dict scene-id -> function for hook, ex1, ex2, ex3; writes index.html + compositions/"""
    os.makedirs(os.path.join(here, 'compositions'), exist_ok=True)
    allb = dict(builders, verdict=build_verdict, end=build_end, caps=build_caps)
    for name in ('hook', 'ex1', 'ex2', 'ex3', 'verdict', 'end', 'caps'):
        open(os.path.join(here, 'compositions', name + '.html'), 'w').write(allb[name]())
    open(os.path.join(here, 'index.html'), 'w').write(build_index())
    print('scenes', {k: (round(a, 2), round(b, 2)) for k, (a, b) in S.items()})
