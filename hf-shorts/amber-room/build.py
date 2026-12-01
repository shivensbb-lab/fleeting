"""Amber Room cold case as a HyperFrames short: case-specific scenes on the shared engine.
usage: python3 build.py   (writes index.html and compositions/*.html)
Facts: gift of Frederick William I of Prussia to Peter the Great, 1716; about six tonnes of amber; installed at the Catherine Palace;
dismantled by German troops in about 36 hours in October 1941 and taken to Königsberg Castle; last recorded crated there in early 1945;
the castle was bombed in August 1944 and burned in the 1945 fighting; Königsberg is now Kaliningrad. Fate unknown.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
from hfcase import *

init(os.path.join(HERE, '..', '..', 'cold-cases', 'amber-room'),
     dict(ink='#2B1A10', ink2='#4A2E1A', paper='#F3E6CF', cream='#FFF6E6', brass='#E89B2C', blue='#3D6E8C', red='#C8402E'),
     'CASE No.1945-AR', 'Where did it go?',
     [('A', 'Burned in 1945', 'THE CASTLE WAS BOMBED'),
      ('B', 'Hidden in a bunker', 'TREASURE HUNTERS STILL DIG'),
      ('C', 'Sunk on a ship', 'SOME BLAME A SUNKEN SHIP')],
     iris_at=(760, 700), question_hi=['go?'], cap_size=42)

AMB = '#E89B2C'; AMB2 = '#C9731C'; AMB3 = '#F6C46A'

def panel(pid, pts, cls='panel'):
    """an amber panel: polygon with a lighter inset border"""
    p = ' '.join(f'{x:.0f},{y:.0f}' for x, y in pts)
    cx = sum(x for x, _ in pts) / 4; cy = sum(y for _, y in pts) / 4
    inner = ' '.join(f'{cx + (x - cx) * .78:.0f},{cy + (y - cy) * .78:.0f}' for x, y in pts)
    return (f'<g class="{cls}" id="{pid}"><polygon points="{p}" fill="{AMB2}" stroke="{C["ink"]}" stroke-width="4"/>'
            f'<polygon points="{inner}" fill="{AMB}" stroke="{AMB3}" stroke-width="5"/>'
            f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="10" fill="{AMB3}"/></g>')

def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

# ---------------------------------------------------------------- hook: a glowing room, then an empty one
def build_hook():
    sid = 'hook'; D = S[sid][1]
    bx0, bx1, by0, by1 = 330, 750, 700, 960          # back wall
    fx0, fx1, fy0, fy1 = 110, 970, 620, 1080          # front opening
    panels = []; k = 0
    for r in range(2):
        for c in range(3):
            x0 = bx0 + 12 + c * (bx1 - bx0 - 24) / 3; x1 = x0 + (bx1 - bx0 - 24) / 3 - 10
            y0 = by0 + 12 + r * (by1 - by0 - 24) / 2; y1 = y0 + (by1 - by0 - 24) / 2 - 10
            panels.append(panel(f'hk-p{k}', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'hk-pn')); k += 1
    for side in (0, 1):                              # side walls: two panels each, in perspective
        A = (fx0, fy0) if side == 0 else (fx1, fy0); B = (bx0, by0) if side == 0 else (bx1, by0)
        Cc = (bx0, by1) if side == 0 else (bx1, by1); Dd = (fx0, fy1) if side == 0 else (fx1, fy1)
        for j in range(2):
            t0, t1 = .06 + j * .47, .47 + j * .47
            top0, top1 = lerp(A, B, t0), lerp(A, B, t1); bot0, bot1 = lerp(Dd, Cc, t0), lerp(Dd, Cc, t1)
            panels.append(panel(f'hk-p{k}', [lerp(top0, bot0, .06), lerp(top1, bot1, .06), lerp(top1, bot1, .94), lerp(top0, bot0, .94)], 'hk-pn')); k += 1
    tv = W('v1', 'vanished'); tww = W('v1', 'world'); t_out = D - 0.36
    body = f"""
    <div class="bg" style="background:{C['paper']}"></div>
    <div id="hk-cam" style="position:absolute;inset:0">
      <svg width="1080" height="1920">
        <defs><linearGradient id="hk-sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
          <clipPath id="hk-room"><polygon points="{fx0},{fy0} {fx1},{fy0} {fx1},{fy1} {fx0},{fy1}"/></clipPath></defs>
        <g clip-path="url(#hk-room)">
          <rect x="{fx0}" y="{fy0}" width="{fx1 - fx0}" height="{fy1 - fy0}" fill="{C['ink2']}"/>
          <polygon points="{fx0},{fy1} {bx0},{by1} {bx1},{by1} {fx1},{fy1}" fill="{C['ink']}"/>
          <polygon points="{fx0},{fy0} {bx0},{by0} {bx1},{by0} {fx1},{fy0}" fill="#3A2416"/>
          <rect x="{bx0}" y="{by0}" width="{bx1 - bx0}" height="{by1 - by0}" fill="#3A2416" stroke="{C['ink']}" stroke-width="4"/>
          {''.join(panels)}
          <rect id="hk-shine" x="-300" y="{fy0}" width="260" height="{fy1 - fy0}" fill="url(#hk-sh)" opacity=".7"/>
        </g>
        <rect x="{fx0}" y="{fy0}" width="{fx1 - fx0}" height="{fy1 - fy0}" fill="none" stroke="{C['ink']}" stroke-width="8"/>
        <circle id="hk-door" cx="540" cy="{(by0 + by1) / 2:.0f}" r="0" fill="{C['cream']}"/>
      </svg>
      <div class="tag mono" id="hk-tag">{K['case_no']} · <span style="color:{C['red']}">UNSOLVED</span></div>
      <div class="head" id="hk-title" style="top:340px;font-size:88px">{words_html('A room of amber vanished', prefix='hk-w', hi={'amber': AMB2, 'vanished': C['red']})}</div>
      <div class="stamp light" id="hk-stamp" style="left:580px;top:975px;font-size:54px;background:{C['paper']}">1945</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#hk-shine', {{ x: 0 }}, {{ x: 1500, duration: 2.0, ease: 'power1.inOut' }}, 0);
    slam('#hk-stamp', 0.9, -8); shake('#hk-cam', 0.9, 12);
    // on "vanished" the panels go, one after another, leaving bare walls
    tl.to('.hk-pn', {{ opacity: 0, scale: 0.6, transformOrigin: '50% 50%', filter: 'blur(6px)', duration: 0.28, ease: 'power3.in', stagger: {{ each: 0.07, from: 'center' }} }}, {tv - 0.05:.3f});
    // zoom through the empty back wall into exhibit 1
    tl.to('#hk-tag, #hk-title, #hk-stamp', {{ opacity: 0, filter: 'blur(10px)', duration: 0.18, ease: 'power3.in' }}, {t_out - 0.05:.3f});
    tl.to('#hk-door', {{ attr: {{ r: 1700 }}, duration: 0.34, ease: 'power3.in' }}, {t_out:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 1: six tonnes, a gift to Peter the Great
def build_ex1():
    sid = 'ex1'; D = S[sid][1] - S[sid][0]
    t6 = W('v2', 'six'); tam = W('v2', 'amber'); tpe = W('v2', 'peter')
    px, py = 540, 690
    chunks = ''.join(f'<polygon class="e1-a" points="{x - 30},{y} {x - 10},{y - 34} {x + 22},{y - 28} {x + 34},{y + 4} {x + 6},{y + 24} {x - 24},{y + 18}" fill="{AMB if i % 2 else AMB3}" stroke="{C["ink"]}" stroke-width="4"/>'
                     for i, (x, y) in enumerate(((250, 900), (310, 896), (370, 902), (280, 862), (340, 858), (310, 822))))
    body = f"""
    <div class="bg" style="background:{C['cream']}"></div>
    <div id="e1-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e1-num" style="left:330px;top:120px">01</div>
      <div class="tag mono" id="e1-tag">EXHIBIT 01 · PRUSSIA → RUSSIA</div>
      <div class="head" id="e1-head" style="top:345px;font-size:96px"><span class="w" id="e1-w0" style="color:{C['red']}">6 tonnes</span><br><span class="w" id="e1-w1">of amber</span></div>
      <div class="mono" id="e1-gift" style="position:absolute;left:120px;top:560px;font-size:32px;color:{C['ink2']}">GIFT TO PETER THE GREAT · 1716</div>
      <svg width="1080" height="1920">
        <rect x="{px - 12}" y="{py}" width="24" height="380" fill="{C['ink']}"/><rect x="{px - 110}" y="1060" width="220" height="20" rx="8" fill="{C['ink']}"/>
        <g id="e1-beam">
          <rect x="{px - 300}" y="{py - 10}" width="600" height="20" rx="10" fill="{C['ink2']}"/>
          <g id="e1-lp"><line x1="{px - 290}" y1="{py}" x2="{px - 290}" y2="910" stroke="{C['ink']}" stroke-width="4"/>
            <path d="M{px - 400},910 L{px - 180},910 Q{px - 290},990 {px - 400},910 Z" fill="{C['ink2']}"/>{chunks}</g>
          <g id="e1-rp"><line x1="{px + 290}" y1="{py}" x2="{px + 290}" y2="910" stroke="{C['ink']}" stroke-width="4"/>
            <path d="M{px + 180},910 L{px + 400},910 Q{px + 290},990 {px + 180},910 Z" fill="{C['ink2']}"/></g>
        </g>
        <circle cx="{px}" cy="{py}" r="16" fill="{AMB}" stroke="{C['ink']}" stroke-width="4"/>
      </svg>
      <div class="stamp" id="e1-stamp" style="left:520px;top:960px;font-size:52px">ROYAL GIFT</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e1-num', {{ opacity: 0, x: 60 }}, {{ opacity: .55, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.02);
    tl.fromTo('#e1-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15 }}, 0.05);
    wordsIn('#e1-w0', {L(sid, t6) - .05:.3f}); wordsIn('#e1-w1', {L(sid, tam) - .05:.3f});
    tl.fromTo('#e1-gift', {{ opacity: 0, filter: 'blur(8px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.18, ease: 'power4.out' }}, {L(sid, tpe) - .1:.3f});
    // amber drops into the left pan and the beam tips under the weight (pans stay level)
    tl.fromTo('.e1-a', {{ y: -420, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.36, ease: 'power3.in', stagger: 0.12 }}, {L(sid, t6) - 0.3:.3f});
    tl.fromTo('#e1-beam', {{ rotation: 0, svgOrigin: '{px} {py}' }}, {{ rotation: -9, svgOrigin: '{px} {py}', duration: 1.0, ease: 'elastic.out(1, 0.6)' }}, {L(sid, t6) + 0.2:.3f});
    tl.fromTo('#e1-lp', {{ rotation: 0, svgOrigin: '{px - 290} {py}' }}, {{ rotation: 9, svgOrigin: '{px - 290} {py}', duration: 1.0, ease: 'elastic.out(1, 0.6)' }}, {L(sid, t6) + 0.2:.3f});
    tl.fromTo('#e1-rp', {{ rotation: 0, svgOrigin: '{px + 290} {py}' }}, {{ rotation: 9, svgOrigin: '{px + 290} {py}', duration: 1.0, ease: 'elastic.out(1, 0.6)' }}, {L(sid, t6) + 0.2:.3f});
    slam('#e1-stamp', {L(sid, stamps()[1]):.3f}, -6); shake('#e1-cam', {L(sid, stamps()[1]):.3f}, 10);
    tl.to('#e1-cam', {{ x: -1250, duration: 0.3, ease: 'power3.in' }}, D - 0.3);
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 2: taken apart in 36 hours
def build_ex2():
    sid = 'ex2'; D = S[sid][1] - S[sid][0]
    t41 = W('v3', '1941'); tge = W('v3', 'german'); tap = W('v3', 'apart'); t36 = W('v3', '36')
    tiles = []; k = 0
    for r in range(3):
        for c in range(3):
            x0 = 250 + c * 200; y0 = 640 + r * 105
            tiles.append(panel(f'e2-p{k}', [(x0, y0), (x0 + 180, y0), (x0 + 180, y0 + 92), (x0, y0 + 92)], 'e2-pn')); k += 1
    body = f"""
    <div class="bg paper"></div>
    <div class="bg" id="e2-flood" style="background:{C['ink']};opacity:0"></div>
    <div id="e2-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e2-num" style="left:330px;top:120px">02</div>
      <div class="tag mono" id="e2-tag">EXHIBIT 02 · CATHERINE PALACE</div>
      <div class="head" id="e2-head" style="top:345px;font-size:84px"><span class="w" id="e2-w0" style="color:{C['red']}">1941:</span> <span class="w" id="e2-w1">taken apart</span><br><span class="w" id="e2-w2">in</span> <span class="w" id="e2-w3" style="color:{C['red']}">36 hours</span></div>
      <svg width="1080" height="1920">
        <rect x="230" y="620" width="620" height="345" fill="#3A2416"/>
        {''.join(tiles)}
        <g id="e2-crates">{''.join(f'<rect x="{250 + i * 200}" y="985" width="180" height="90" rx="6" fill="#8A6A48" stroke="{C["ink"]}" stroke-width="5"/><line x1="{250 + i * 200}" y1="1030" x2="{430 + i * 200}" y2="1030" stroke="{C["ink"]}" stroke-width="4"/>' for i in range(3))}</g>
      </svg>
      <div class="stamp light" id="e2-stamp" style="left:380px;top:740px;font-size:60px;background:{C['paper']}">LOOTED</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e2-cam', {{ x: 1250 }}, {{ x: 0, duration: 0.42, ease: 'expo.out' }}, 0);
    tl.fromTo('#e2-tag', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, 0.15);
    wordsIn('#e2-w0', {L(sid, t41) - .05:.3f}); wordsIn('#e2-w1', {L(sid, tap) - .3:.3f}); wordsIn('#e2-w2, #e2-w3', {L(sid, t36) - .1:.3f});
    tl.fromTo('#e2-crates', {{ y: 140, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.5, ease: 'expo.out' }}, {L(sid, tge) - 0.6:.3f});
    // panel by panel the wall is stripped and packed into the crates below
    tl.to('.e2-pn', {{ y: (i) => 360 - Math.floor(i / 3) * 105, x: (i) => 0, scale: 0.45, transformOrigin: '50% 100%', opacity: 0, duration: 0.42, ease: 'power3.in', stagger: 0.17 }}, {L(sid, tge):.3f});
    slam('#e2-stamp', {L(sid, stamps()[2]):.3f}, 6); shake('#e2-cam', {L(sid, stamps()[2]):.3f}, 10);
    tl.to('#e2-flood', {{ opacity: 1, duration: 0.4, ease: 'power2.inOut' }}, {D - 0.42:.3f});
    tl.to('#e2-head .w, #e2-tag, #e2-num, #e2-stamp', {{ opacity: 0, duration: 0.25, ease: 'power3.in' }}, {D - 0.42:.3f});
    tl.to('#e2-cam svg', {{ opacity: 0, filter: 'blur(8px)', duration: 0.16, ease: 'power3.in' }}, {D - 0.17:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 3: last seen in Königsberg, 1945
def build_ex3():
    sid = 'ex3'
    tla = W('v4', 'last'); tca = W('v4', 'castle'); tko = W('v4', 'königsberg'); t45 = W('v4', '1945')
    castle = ('M150,1040 L150,760 L190,760 L190,730 L230,730 L230,760 L270,760 L270,640 L300,640 L300,610 L340,610 L340,640 L370,640 L370,760 '
              'L710,760 L710,640 L740,640 L740,610 L780,610 L780,640 L810,640 L810,760 L850,760 L850,730 L890,730 L890,760 L930,760 L930,1040 Z')
    crates = ''.join(f'<g class="e3-c" id="e3-c{i}"><rect x="{x}" y="{y}" width="120" height="80" rx="6" fill="#8A6A48" stroke="{C["cream"]}" stroke-width="4"/>'
                     f'<line x1="{x}" y1="{y}" x2="{x + 120}" y2="{y + 80}" stroke="{C["cream"]}" stroke-width="3"/></g>'
                     for i, (x, y) in enumerate(((400, 960), (530, 960), (465, 880))))
    body = f"""
    <div class="bg inkbg"></div>
    <div id="e3-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e3-num" style="left:330px;top:120px;opacity:.4">03</div>
      <div class="tag mono" id="e3-tag" style="color:{C['brass']}">EXHIBIT 03 · NOW KALININGRAD</div>
      <div class="head" id="e3-head" style="top:345px;font-size:84px;color:{C['cream']}"><span class="w" id="e3-w0">Last seen:</span><br><span class="w" id="e3-w1" style="color:{AMB}">Königsberg,</span> <span class="w" id="e3-w2" style="color:{C['red']}">1945</span></div>
      <svg width="1080" height="1920">
        <path id="e3-castle" d="{castle}" fill="{C['ink2']}" stroke="{AMB}" stroke-width="5"/>
        <rect x="380" y="860" width="290" height="180" fill="#1E120A"/>
        <rect id="e3-glow" x="380" y="860" width="290" height="180" fill="{AMB}" opacity=".25"/>
        {crates}
        <text id="e3-q" x="525" y="980" text-anchor="middle" font-family="Archivo Black" font-size="110" fill="{C['red']}" opacity="0">?</text>
      </svg>
      <div class="stamp light" id="e3-stamp" style="left:560px;top:655px;background:{C['ink']}">MISSING</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e3-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15 }}, 0.12);
    tl.fromTo('#e3-num', {{ opacity: 0, x: 60 }}, {{ opacity: .4, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.05);
    tl.fromTo('#e3-castle', {{ y: 80, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.7, ease: 'expo.out' }}, 0.1);
    tl.fromTo('.e3-c', {{ y: -60, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.4, ease: 'expo.out', stagger: 0.1 }}, {L(sid, W('v4', 'crates')) - 0.1:.3f});
    wordsIn('#e3-w0', {L(sid, tla) - .05:.3f}); wordsIn('#e3-w1', {L(sid, tko) - .1:.3f}); wordsIn('#e3-w2', {L(sid, t45) - .05:.3f});
    slam('#e3-stamp', {L(sid, stamps()[3]):.3f}, 6); shake('#e3-cam', {L(sid, stamps()[3]):.3f}, 10);
    // the light in the castle goes out and the crates with it
    tl.to('#e3-glow', {{ opacity: 0, duration: 0.6, ease: 'power2.inOut' }}, {L(sid, t45) - 0.3:.3f});
    tl.to('.e3-c', {{ opacity: 0, filter: 'blur(6px)', duration: 0.3, ease: 'power3.in', stagger: 0.12 }}, {L(sid, t45) - 0.2:.3f});
    tl.fromTo('#e3-q', {{ opacity: 0, scale: 0.3, transformOrigin: '50% 50%' }}, {{ opacity: 1, scale: 1, transformOrigin: '50% 50%', duration: 0.4, ease: 'back.out(2.2)' }}, {L(sid, t45) + 0.3:.3f});
"""
    return scene(sid, body, script)

if __name__ == '__main__':
    write(HERE, dict(hook=build_hook, ex1=build_ex1, ex2=build_ex2, ex3=build_ex3))
