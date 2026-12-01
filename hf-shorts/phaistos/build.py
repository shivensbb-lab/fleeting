"""Phaistos Disc cold case as a HyperFrames short: case-specific scenes on the shared engine.
usage: python3 build.py   (writes index.html and compositions/*.html)
Facts: fired clay disc found by Luigi Pernier in 1908 in the Minoan palace of Phaistos, Crete; dated c. 1850-1600 BC; 241 signs
(45 distinct) pressed with stamps in a spiral on both faces; no other text in this script is known; it has never been
thermoluminescence-dated, and a minority argue it is a forgery. Signs drawn here are simplified shapes, not the disc's real glyphs.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
from hfcase import *

init(os.path.join(HERE, '..', '..', 'cold-cases', 'phaistos'),
     dict(ink='#2A1C14', ink2='#4B3424', paper='#F2E7D6', cream='#FBF4E8', brass='#D98A3D', blue='#2E7DA6', red='#B8432F'),
     'CASE No.1700BC-PD', 'What is it?',
     [('A', 'A prayer', 'A HYMN TO A GODDESS?'),
      ('B', 'A calendar', 'SIGNS COUNTING DAYS?'),
      ('C', 'A clever fake', 'NEVER LAB-DATED')],
     iris_at=(540, 760), question_hi=['it?'], cap_size=42)

CLAY = '#C98B5A'; CLAY2 = '#A86C40'

def glyph(i, x, y, s=1.0, col=None):
    """one of 10 simplified stamped signs, centred on x,y (about 40 px * s)"""
    col = col or C['ink']; w = f'stroke="{col}" stroke-width="{3.2 * s:.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    k = i % 10; S_ = lambda v: f'{v * s:.1f}'
    if k == 0: return f'<g {w}><circle cx="{x}" cy="{y}" r="{S_(16)}"/>' + ''.join(f'<circle cx="{x + 9 * s * math.cos(a * 2 * math.pi / 6):.1f}" cy="{y + 9 * s * math.sin(a * 2 * math.pi / 6):.1f}" r="{S_(2)}" fill="{col}"/>' for a in range(6)) + '</g>'
    if k == 1: return f'<g {w}><path d="M{x - 16 * s},{y - 8 * s} L{x + 16 * s},{y - 8 * s}"/>' + ''.join(f'<path d="M{x - 14 * s + j * 7 * s},{y - 8 * s} L{x - 14 * s + j * 7 * s},{y + 14 * s}"/>' for j in range(5)) + '</g>'
    if k == 2: return f'<g {w}><path d="M{x - 16 * s},{y} L{x + 14 * s},{y} M{x + 4 * s},{y - 10 * s} L{x + 16 * s},{y} L{x + 4 * s},{y + 10 * s}"/></g>'
    if k == 3: return f'<g {w}><path d="M{x - 16 * s},{y} Q{x - 2 * s},{y - 14 * s} {x + 10 * s},{y} Q{x - 2 * s},{y + 14 * s} {x - 16 * s},{y} M{x + 10 * s},{y} L{x + 17 * s},{y - 7 * s} L{x + 17 * s},{y + 7 * s} Z"/></g>'
    if k == 4: return f'<g {w}><circle cx="{x}" cy="{y + 4 * s}" r="{S_(9)}"/>' + ''.join(f'<path d="M{x - 9 * s + j * 4.5 * s},{y - 4 * s} L{x - 11 * s + j * 5.5 * s},{y - 16 * s}"/>' for j in range(5)) + '</g>'
    if k == 5: return f'<g {w}><path d="M{x - 16 * s},{y} Q{x - 8 * s},{y - 12 * s} {x},{y} T{x + 16 * s},{y}"/></g>'
    if k == 6: return f'<g {w}><path d="M{x - 14 * s},{y + 12 * s} L{x - 14 * s},{y - 2 * s} L{x},{y - 14 * s} L{x + 14 * s},{y - 2 * s} L{x + 14 * s},{y + 12 * s} Z"/></g>'
    if k == 7: return f'<g {w}><path d="M{x - 14 * s},{y + 10 * s} Q{x - 10 * s},{y - 14 * s} {x + 14 * s},{y - 10 * s}"/></g>'
    if k == 8: return f'<g {w}><path d="M{x},{y - 16 * s} L{x},{y + 16 * s} M{x - 14 * s},{y - 8 * s} L{x + 14 * s},{y + 8 * s} M{x + 14 * s},{y - 8 * s} L{x - 14 * s},{y + 8 * s}"/></g>'
    return f'<g {w}><ellipse cx="{x}" cy="{y}" rx="{S_(16)}" ry="{S_(9)}"/><circle cx="{x}" cy="{y}" r="{S_(4)}" fill="{col}"/></g>'

def disc(cx, cy, R, did):
    turns = 3.4; pts = []
    for j in range(240):
        t = j / 239; a = t * turns * 2 * math.pi; r = R * (0.16 + 0.78 * t)
        pts.append(f'{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}')
    gl = []
    for j in range(34):
        t = 0.08 + j / 34 * 0.88; a = t * turns * 2 * math.pi + 0.35; r = R * (0.16 + 0.78 * t) - R * 0.11
        if r < R * 0.2: continue
        gl.append(glyph(j * 3, round(cx + r * math.cos(a), 1), round(cy + r * math.sin(a), 1), 0.62 + 0.38 * t))
    return (f'<g id="{did}"><circle cx="{cx}" cy="{cy}" r="{R + 10}" fill="{CLAY2}"/><circle cx="{cx}" cy="{cy}" r="{R}" fill="{CLAY}" stroke="{C["ink"]}" stroke-width="6"/>'
            f'<polyline points="{" ".join(pts)}" fill="none" stroke="{C["ink"]}" stroke-width="4" opacity=".75"/>{"".join(gl)}</g>')

# ---------------------------------------------------------------- hook: the disc turns; nobody can read it
def build_hook():
    sid = 'hook'; D = S[sid][1]
    cx, cy, R = 540, 830, 215
    t3 = W('v1', '3'); t_out = D - 0.36
    body = f"""
    <div class="bg paper"></div>
    <div id="hk-cam" style="position:absolute;inset:0">
      <svg width="1080" height="1920">
        {disc(cx, cy, R, 'hk-disc')}
        <circle id="hk-door" cx="{cx}" cy="{cy}" r="0" fill="{C['cream']}"/>
      </svg>
      <div class="tag mono" id="hk-tag">{K['case_no']} · <span style="color:{C['red']}">UNSOLVED</span></div>
      <div class="head" id="hk-title" style="top:340px;font-size:92px">{words_html('Nobody can read this', prefix='hk-w', hi={'read': C['red']})}</div>
      <div class="mono" id="hk-age" style="position:absolute;left:120px;top:540px;font-size:36px;color:{C['ink2']}">3,500+ YEARS OLD</div>
      <div class="stamp" id="hk-stamp" style="left:560px;top:975px;font-size:52px">c.1700 BC</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#hk-disc', {{ rotation: 0, svgOrigin: '{cx} {cy}' }}, {{ rotation: 38, svgOrigin: '{cx} {cy}', duration: D, ease: 'none' }}, 0);
    slam('#hk-stamp', 0.9, -8); shake('#hk-cam', 0.9, 12);
    tl.fromTo('#hk-age', {{ opacity: 0, filter: 'blur(8px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.18, ease: 'power4.out' }}, {t3 - 0.05:.3f});
    // zoom through the centre of the spiral into exhibit 1
    tl.to('#hk-tag, #hk-title, #hk-age, #hk-stamp', {{ opacity: 0, filter: 'blur(10px)', duration: 0.18, ease: 'power3.in' }}, {t_out - 0.05:.3f});
    tl.to('#hk-disc', {{ scale: 2.6, svgOrigin: '{cx} {cy}', duration: 0.34, ease: 'power3.in' }}, {t_out:.3f});
    tl.to('#hk-door', {{ attr: {{ r: 1700 }}, duration: 0.3, ease: 'power3.in' }}, {t_out + 0.06:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 1: found 1908, a palace on Crete
def build_ex1():
    sid = 'ex1'; D = S[sid][1] - S[sid][0]
    P = lambda lon, lat: (round(140 + (lon - 23.5) * 285, 1), round(830 - (lat - 35.25) * 350, 1))
    outline = [(23.52, 35.29), (23.58, 35.55), (23.75, 35.62), (23.98, 35.52), (24.15, 35.52), (24.28, 35.36), (24.55, 35.38), (25.02, 35.42),
               (25.35, 35.33), (25.62, 35.33), (25.75, 35.18), (26.10, 35.22), (26.30, 35.30), (26.25, 35.10), (26.12, 35.00), (25.85, 35.03),
               (25.50, 34.98), (25.08, 34.95), (24.75, 34.93), (24.48, 35.12), (24.20, 35.20), (23.85, 35.22), (23.55, 35.22)]
    pts = ' '.join(f'{x},{y}' for x, y in map(lambda p: P(*p), outline))
    phx, phy = P(24.81, 35.05)
    t08 = W('v2', '1908'); tpa = W('v2', 'palace'); tcr = W('v2', 'crete')
    body = f"""
    <div class="bg" style="background:#BFD8E3"></div>
    <div id="e1-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e1-num" style="left:330px;top:120px;opacity:.5">01</div>
      <div class="tag mono" id="e1-tag">EXHIBIT 01 · LUIGI PERNIER'S DIG</div>
      <div class="head" id="e1-head" style="top:345px;font-size:88px"><span class="w" id="e1-w0" style="color:{C['red']}">1908:</span> <span class="w" id="e1-w1">a palace</span><br><span class="w" id="e1-w2">on Crete</span></div>
      <svg width="1080" height="1920">
        <polygon id="e1-crete" points="{pts}" fill="{C['paper']}" stroke="{C['ink']}" stroke-width="6" stroke-linejoin="round"/>
        <text x="620" y="660" font-family="JetBrains Mono" font-weight="700" font-size="28" fill="{C['blue']}">AEGEAN SEA</text>
        <text x="680" y="1010" font-family="JetBrains Mono" font-weight="700" font-size="28" fill="{C['blue']}">LIBYAN SEA</text>
        <g id="e1-pin"><path d="M{phx},{phy} C{phx - 30},{phy - 40} {phx - 30},{phy - 80} {phx},{phy - 86} C{phx + 30},{phy - 80} {phx + 30},{phy - 40} {phx},{phy} Z" fill="{C['red']}" stroke="{C['ink']}" stroke-width="4"/>
          <circle cx="{phx}" cy="{phy - 56}" r="10" fill="{C['cream']}"/></g>
      </svg>
      <div class="stamp" id="e1-stamp" style="left:230px;top:950px;font-size:52px">PHAISTOS</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e1-num', {{ opacity: 0, x: 60 }}, {{ opacity: .5, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.02);
    tl.fromTo('#e1-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15 }}, 0.05);
    tl.fromTo('#e1-crete', {{ scale: 0.9, opacity: 0, transformOrigin: '50% 50%' }}, {{ scale: 1, opacity: 1, transformOrigin: '50% 50%', duration: 0.8, ease: 'expo.out' }}, 0.1);
    wordsIn('#e1-w0', {L(sid, t08) - .05:.3f}); wordsIn('#e1-w1', {L(sid, tpa) - .05:.3f}); wordsIn('#e1-w2', {L(sid, tcr) - .05:.3f});
    tl.fromTo('#e1-pin', {{ y: -400, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.55, ease: 'bounce.out' }}, {L(sid, t08) - 0.1:.3f});
    slam('#e1-stamp', {L(sid, stamps()[1]):.3f}, -6); shake('#e1-cam', {L(sid, stamps()[1]):.3f}, 10);
    tl.to('#e1-cam', {{ x: -1250, duration: 0.3, ease: 'power3.in' }}, D - 0.3);
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 2: 241 signs, stamped like printing
def build_ex2():
    sid = 'ex2'; D = S[sid][1] - S[sid][0]
    t241 = W('v3', '241'); tst = W('v3', 'stamps'); tpr = W('v3', 'printing')
    slots = [(200 + (j % 8) * 97, 760 if j < 8 else 870) for j in range(16)]
    marks = ''.join(f'<g class="e2-g" id="e2-g{j}">{glyph(j * 7 + 2, x, y, 1.15)}</g>' for j, (x, y) in enumerate(slots))
    p0 = L(sid, t241) - 0.4; step = 0.2
    press = []
    for j, (x, y) in enumerate(slots):
        t = p0 + j * step
        press.append(f"    tl.to('#e2-tool', {{ x: {x - 540}, y: {y - 760}, duration: {step * .45:.3f}, ease: 'power2.inOut' }}, {t:.3f});")
        press.append(f"    tl.to('#e2-tool', {{ y: {y - 760 + 34}, duration: {step * .25:.3f}, ease: 'power3.in' }}, {t + step * .45:.3f});")
        press.append(f"    tl.fromTo('#e2-g{j}', {{ opacity: 0, scale: 1.3, transformOrigin: '50% 50%' }}, {{ opacity: 1, scale: 1, transformOrigin: '50% 50%', duration: 0.12 }}, {t + step * .7:.3f});")
        press.append(f"    tl.to('#e2-tool', {{ y: {y - 760}, duration: {step * .3:.3f}, ease: 'power2.out' }}, {t + step * .7:.3f});")
    body = f"""
    <div class="bg paper"></div>
    <div class="bg" id="e2-flood" style="background:{C['ink']};opacity:0"></div>
    <div id="e2-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e2-num" style="left:330px;top:120px">02</div>
      <div class="tag mono" id="e2-tag">EXHIBIT 02 · BOTH FACES, ONE SPIRAL</div>
      <div class="head" id="e2-head" style="top:345px;font-size:88px"><span class="w" id="e2-w0" style="color:{C['red']}">241 signs,</span><br><span class="w" id="e2-w1">stamped</span></div>
      <svg width="1080" height="1920">
        <rect x="140" y="700" width="800" height="240" rx="40" fill="{CLAY}" stroke="{C['ink']}" stroke-width="6"/>
        {marks}
        <g id="e2-tool"><rect x="515" y="{760 - 150}" width="50" height="100" rx="10" fill="{C['ink2']}"/><rect x="505" y="{760 - 60}" width="70" height="36" rx="8" fill="{C['brass']}" stroke="{C['ink']}" stroke-width="4"/></g>
      </svg>
      <div class="stamp" id="e2-stamp" style="left:470px;top:975px;font-size:50px">EARLY PRINTING?</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e2-cam', {{ x: 1250 }}, {{ x: 0, duration: 0.42, ease: 'expo.out' }}, 0);
    tl.fromTo('#e2-tag', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, 0.15);
    wordsIn('#e2-w0', {L(sid, t241) - .05:.3f}); wordsIn('#e2-w1', {L(sid, tst) - .05:.3f});
    // a stamp presses sign after sign into the clay, like type
{chr(10).join(press)}
    slam('#e2-stamp', {L(sid, stamps()[2]):.3f}, -5); shake('#e2-cam', {L(sid, stamps()[2]):.3f}, 10);
    tl.to('#e2-flood', {{ opacity: 1, duration: 0.4, ease: 'power2.inOut' }}, {D - 0.42:.3f});
    tl.to('#e2-head .w, #e2-tag, #e2-num, #e2-stamp', {{ opacity: 0, duration: 0.25, ease: 'power3.in' }}, {D - 0.42:.3f});
    tl.to('#e2-cam svg', {{ opacity: 0, filter: 'blur(8px)', duration: 0.16, ease: 'power3.in' }}, {D - 0.17:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 3: 45 symbols, no other text
def build_ex3():
    sid = 'ex3'
    t45 = W('v4', '45'); tno = W('v4', 'no'); tfo = W('v4', 'found')
    tiles = ''.join(f'<g class="e3-t"><rect x="{150 + (j % 9) * 88}" y="{600 + (j // 9) * 62}" width="76" height="54" rx="8" fill="{C["ink2"]}"/>'
                    f'{glyph(j * 3 + (j // 10), 188 + (j % 9) * 88, 627 + (j // 9) * 62, 0.85, C["cream"])}</g>' for j in range(45))
    boxes = ''.join(f'<g class="e3-x"><rect x="{150 + i * 265}" y="940" width="245" height="90" rx="12" fill="none" stroke="{C["cream"]}" stroke-width="4" opacity=".7"/>'
                    f'<text x="{272 + i * 265}" y="996" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="26" fill="{C["cream"]}">{n}</text>'
                    f'<text x="{272 + i * 265}" y="935" text-anchor="middle" font-family="Archivo Black" font-size="44" fill="{C["red"]}" class="e3-ne">≠</text></g>'
                    for i, n in enumerate(('LINEAR A', 'LINEAR B', 'HIEROGLYPHS')))
    body = f"""
    <div class="bg inkbg"></div>
    <div id="e3-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e3-num" style="left:330px;top:120px;opacity:.4">03</div>
      <div class="tag mono" id="e3-tag" style="color:{C['brass']}">EXHIBIT 03 · THE SIGN LIST</div>
      <div class="head" id="e3-head" style="top:345px;font-size:88px;color:{C['cream']}"><span class="w" id="e3-w0" style="color:{C['brass']}">45 symbols.</span><br><span class="w" id="e3-w1" style="color:{C['red']}">No match.</span></div>
      <svg width="1080" height="1920">{tiles}{boxes}</svg>
      <div class="stamp light" id="e3-stamp" style="left:300px;top:710px;background:{C['ink']}">ONE OF A KIND</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e3-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15 }}, 0.12);
    tl.fromTo('#e3-num', {{ opacity: 0, x: 60 }}, {{ opacity: .4, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.05);
    // the whole sign list snaps in, one tile a frame
    tl.fromTo('.e3-t', {{ opacity: 0, scale: 0.6, transformOrigin: '50% 50%' }}, {{ opacity: 1, scale: 1, transformOrigin: '50% 50%', duration: 0.22, ease: 'back.out(2)', stagger: 0.033 }}, {L(sid, t45) - 1.1:.3f});
    wordsIn('#e3-w0', {L(sid, t45) - .05:.3f}); wordsIn('#e3-w1', {L(sid, tno) - .05:.3f});
    slam('#e3-stamp', {L(sid, stamps()[3]):.3f}, -6); shake('#e3-cam', {L(sid, stamps()[3]):.3f}, 10);
    tl.fromTo('.e3-x', {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: 'expo.out', stagger: 0.1 }}, {L(sid, tno) - 0.1:.3f});
    tl.fromTo('.e3-ne', {{ opacity: 0, scale: 0.3, transformOrigin: '50% 50%' }}, {{ opacity: 1, scale: 1, transformOrigin: '50% 50%', duration: 0.3, ease: 'back.out(2.5)', stagger: 0.15 }}, {L(sid, W('v4', 'text')):.3f});
"""
    return scene(sid, body, script)

if __name__ == '__main__':
    write(HERE, dict(hook=build_hook, ex1=build_ex1, ex2=build_ex2, ex3=build_ex3))
