"""Tunguska event cold case as a HyperFrames short: case-specific scenes on the shared engine.
usage: python3 build.py   (writes index.html and compositions/*.html)
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
from hfcase import *

init(os.path.join(HERE, '..', '..', 'cold-cases', 'tunguska'),
     dict(ink='#1B2A1F', ink2='#2E4734', paper='#F0EDDF', cream='#FBF8EC', brass='#F0A32F', blue='#3C7DB8', red='#E1442F'),
     'CASE No.1908-TG', 'What hit Siberia?',
     [('A', 'Meteor airburst', 'BLEW UP SEVERAL KM UP'),
      ('B', 'A comet', 'ICE WOULD LEAVE NO ROCK'),
      ('C', 'Something else', 'NOTHING FITS?')],
     iris_at=(640, 910), question_hi=['Siberia?'], cap_size=40)

def rnd(i, k=0):
    """deterministic 0..1 hash"""
    x = math.sin(i * 12.9898 + k * 78.233) * 43758.5453
    return x - math.floor(x)

def pine(tid, x, yb, h, col, trunk):
    return (f'<g id="{tid}"><rect x="{x - 4:.1f}" y="{yb - h * .26:.1f}" width="8" height="{h * .26:.1f}" fill="{trunk}"/>'
            f'<polygon points="{x:.1f},{yb - h:.1f} {x - h * .3:.1f},{yb - h * .2:.1f} {x + h * .3:.1f},{yb - h * .2:.1f}" fill="{col}" stroke="{C["ink"]}" stroke-width="3" stroke-linejoin="round"/></g>')

# ---------------------------------------------------------------- hook: the forest falls
def build_hook():
    sid = 'hook'; D = S[sid][1]
    bx, by = 540, 700                    # blast point, above the forest
    trees = []; anim = []
    rows = [(1010, 165, C['ink2'], 12), (950, 135, '#4A6B4F', 14), (900, 110, '#6E8C70', 16)][::-1]
    t_fall = W('v1', 'flattened'); k = 0
    for yb, h, col, n in rows:
        for i in range(n):
            x = 130 + (i + .5) * (820 / n) + (rnd(k) - .5) * 16
            hh = h * (.85 + rnd(k, 1) * .3)
            trees.append(pine(f'hk-t{k}', round(x, 1), yb, hh, col, C['ink']))
            side = 1 if x >= bx else -1
            delay = abs(x - bx) / 820 * .35 + (1010 - yb) / 400
            anim.append(f"    tl.fromTo('#hk-t{k}', {{ rotation: 0, svgOrigin: '{x:.1f} {yb}' }}, {{ rotation: {side * (78 + rnd(k, 2) * 10):.1f}, svgOrigin: '{x:.1f} {yb}', duration: 0.34, ease: 'power3.in' }}, {t_fall + .08 + delay:.3f});")
            k += 1
    t80 = W('v1', '80'); tmil = W('v1', 'million'); t_out = D - 0.3
    body = f"""
    <div class="bg paper"></div>
    <div class="bg" id="hk-flash" style="background:{C['cream']};opacity:0"></div>
    <div id="hk-cam" style="position:absolute;inset:0">
      <svg width="1080" height="1920" id="hk-svg">
        <circle id="hk-blast" cx="{bx}" cy="{by}" r="60" fill="{C['brass']}" opacity="0"/>
        <rect x="100" y="1008" width="880" height="10" rx="5" fill="{C['ink']}"/>
        {''.join(trees)}
        <circle id="hk-door" cx="{bx}" cy="{by}" r="0" fill="{C['cream']}"/>
      </svg>
      <div class="tag mono" id="hk-tag">{K['case_no']} · <span style="color:{C['red']}">UNSOLVED</span></div>
      <div class="head" id="hk-title" style="top:340px;font-size:92px">{words_html('Something flattened Siberia', prefix='hk-w', hi={'flattened': C['red']})}</div>
      <div class="head" id="hk-big" style="top:330px;text-align:center">
        <div id="hk-80" style="font-size:250px;line-height:.9;color:{C['red']}">80</div>
        <div id="hk-mt" class="mono" style="font-size:58px;margin-top:6px">MILLION TREES</div></div>
      <div class="stamp" id="hk-stamp" style="left:600px;top:680px;font-size:54px">1908</div>
    </div>"""
    script = JS + f"""
    slam('#hk-stamp', 0.9, -8); shake('#hk-cam', 0.9, 12);
    // the blast: a flash, the fireball, then every tree goes down away from it
    tl.fromTo('#hk-flash', {{ opacity: 0 }}, {{ immediateRender: false, keyframes: [{{ opacity: .9, duration: .06 }}, {{ opacity: 0, duration: .5, ease: 'power2.out' }}] }}, {t_fall - .02:.3f});
    tl.fromTo('#hk-blast', {{ attr: {{ r: 20 }}, opacity: 1 }}, {{ immediateRender: false, attr: {{ r: 240 }}, opacity: 0, duration: 0.9, ease: 'expo.out' }}, {t_fall - .02:.3f});
{chr(10).join(anim)}
    shake('#hk-cam', {t_fall + .1:.3f}, 16);
    wordsOut('#hk-title .w', {t80 - 0.3:.3f});
    tl.fromTo('#hk-80', {{ opacity: 0, scale: 0.86, filter: 'blur(10px)' }}, {{ opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.32, ease: 'expo.out' }}, {t80:.3f});
    tl.fromTo('#hk-mt', {{ opacity: 0, filter: 'blur(8px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.18, ease: 'power4.out' }}, {tmil:.3f});
    // zoom through the blast point: its cream core becomes exhibit 1's ground
    tl.to('#hk-tag, #hk-big, #hk-stamp', {{ opacity: 0, filter: 'blur(10px)', duration: 0.18, ease: 'power3.in' }}, {t_out - 0.05:.3f});
    tl.to('#hk-door', {{ attr: {{ r: 1500 }}, duration: 0.3, ease: 'power3.in' }}, {t_out:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 1: 2,000 km2, top-down blowdown
def build_ex1():
    sid = 'ex1'; D = S[sid][1] - S[sid][0]
    cx, cy, R = 540, 800, 235
    segs = []; anim = []
    for i in range(130):
        a = rnd(i) * 2 * math.pi; r = 40 + math.sqrt(rnd(i, 1)) * (R - 40)
        ln = 14 + rnd(i, 2) * 16
        x1, y1 = cx + r * math.cos(a), cy + r * math.sin(a)
        x2, y2 = cx + (r + ln) * math.cos(a), cy + (r + ln) * math.sin(a)
        segs.append(f'<line class="e1-s" id="e1-s{i}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{C["ink2"] if i % 3 else C["ink"]}" stroke-width="5" stroke-linecap="round"/>')
        anim.append((r, i))
    anim.sort()
    t2k = W('v2', '2'); tkn = W('v2', 'knocked'); t_sw = t2k - 0.15
    sw_js = '\n'.join(f"    tl.fromTo('#e1-s{i}', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.12 }}, {L(sid, t_sw) + r / R * 0.9:.3f});" for r, i in anim)
    body = f"""
    <div class="bg" style="background:{C['cream']}"></div>
    <div id="e1-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e1-num" style="left:330px;top:120px">01</div>
      <div class="tag mono" id="e1-tag">EXHIBIT 01 · TOP-DOWN</div>
      <div class="head" id="e1-head" style="top:345px;font-size:84px"><span class="w" id="e1-w0" style="color:{C['red']}">2,000 km²</span><br><span class="w" id="e1-w1">knocked</span> <span class="w" id="e1-w2">flat</span></div>
      <svg width="1080" height="1920">
        <circle cx="{cx}" cy="{cy}" r="{R + 30}" fill="{C['paper']}" stroke="{C['ink']}" stroke-width="4" stroke-dasharray="10 12"/>
        {''.join(segs)}
        <circle id="e1-wave" cx="{cx}" cy="{cy}" r="10" fill="none" stroke="{C['brass']}" stroke-width="14" opacity="0"/>
        <circle cx="{cx}" cy="{cy}" r="14" fill="{C['red']}"/>
      </svg>
      <div class="stamp" id="e1-stamp" style="left:320px;top:930px;font-size:58px">80M TREES</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e1-num', {{ opacity: 0, x: 60 }}, {{ opacity: .55, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.02);
    tl.fromTo('#e1-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15, ease: 'power4.out' }}, 0.05);
    wordsIn('#e1-w0', {L(sid, t2k) - .05:.3f}); wordsIn('#e1-w1', {L(sid, tkn) - .05:.3f}); wordsIn('#e1-w2', {L(sid, tkn) + .2:.3f});
    // the shock wave runs out from the epicentre and lays the forest down behind it
    tl.fromTo('#e1-wave', {{ attr: {{ r: 10 }}, opacity: 1 }}, {{ attr: {{ r: {R + 30} }}, opacity: 0.2, duration: 0.95, ease: 'power2.out' }}, {L(sid, t_sw):.3f});
{sw_js}
    slam('#e1-stamp', {L(sid, stamps()[1]):.3f}, -6); shake('#e1-cam', {L(sid, stamps()[1]):.3f}, 10);
    tl.to('#e1-cam', {{ x: -1250, duration: 0.3, ease: 'power3.in' }}, D - 0.3);
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 2: the glowing nights
def build_ex2():
    sid = 'ex2'; D = S[sid][1] - S[sid][0]
    px0, py0, pw, ph = 140, 640, 800, 400
    stars = ''.join(f'<circle cx="{px0 + 30 + rnd(i, 3) * (pw - 60):.1f}" cy="{py0 + 30 + rnd(i, 4) * (ph - 170):.1f}" r="{2 + rnd(i, 5) * 3:.1f}" fill="{C["cream"]}"/>' for i in range(40))
    roofs = (f'M{px0},{py0 + ph} L{px0},{py0 + ph - 90} L{px0 + 90},{py0 + ph - 90} L{px0 + 130},{py0 + ph - 140} L{px0 + 170},{py0 + ph - 90} '
             f'L{px0 + 260},{py0 + ph - 90} L{px0 + 260},{py0 + ph - 170} L{px0 + 300},{py0 + ph - 170} L{px0 + 300},{py0 + ph - 110} L{px0 + 420},{py0 + ph - 110} '
             f'L{px0 + 470},{py0 + ph - 160} L{px0 + 520},{py0 + ph - 110} L{px0 + 640},{py0 + ph - 110} L{px0 + 640},{py0 + ph - 200} L{px0 + 680},{py0 + ph - 230} '
             f'L{px0 + 720},{py0 + ph - 200} L{px0 + 720},{py0 + ph - 100} L{px0 + pw},{py0 + ph - 100} L{px0 + pw},{py0 + ph} Z')
    tn = W('v3', 'nights'); tsk = W('v3', 'skies'); tov = W('v3', 'over'); teu = W('v3', 'europe'); tgl = W('v3', 'glowed'); trd = W('v3', 'read')
    t_flood = D - 0.42
    body = f"""
    <div class="bg paper" id="e2-bg"></div>
    <div class="bg" id="e2-flood" style="background:{C['ink']};opacity:0"></div>
    <div id="e2-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e2-num" style="left:330px;top:120px">02</div>
      <div class="tag mono" id="e2-tag">EXHIBIT 02 · <span id="e2-date">JUNE 1908</span></div>
      <div class="head" id="e2-head" style="top:350px;font-size:84px"><span class="w" id="e2-w0">Skies</span> <span class="w" id="e2-w1">over</span> <span class="w" id="e2-w2">Europe</span> <span class="w" id="e2-w3" style="color:{C['red']}">glowed</span></div>
      <svg width="1080" height="1920">
        <defs><linearGradient id="e2-g" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{C['brass']}"/><stop offset=".55" stop-color="#F6C873"/><stop offset="1" stop-color="{C['blue']}"/></linearGradient>
          <clipPath id="e2-clip"><rect x="{px0}" y="{py0}" width="{pw}" height="{ph}" rx="26"/></clipPath></defs>
        <g clip-path="url(#e2-clip)">
          <rect x="{px0}" y="{py0}" width="{pw}" height="{ph}" fill="{C['ink']}"/>
          <rect id="e2-glow" x="{px0}" y="{py0}" width="{pw}" height="{ph}" fill="url(#e2-g)" opacity="0"/>
          <g id="e2-stars">{stars}</g>
          <path d="{roofs}" fill="{C['ink']}"/>
          <g id="e2-paper"><rect x="{px0 + 470}" y="{py0 + ph - 150}" width="190" height="130" rx="6" fill="{C['cream']}" stroke="{C['ink']}" stroke-width="4"/>
            {''.join(f'<line x1="{px0 + 490}" y1="{py0 + ph - 122 + j * 18}" x2="{px0 + 640 - (j % 2) * 30}" y2="{py0 + ph - 122 + j * 18}" stroke="{C["ink"]}" stroke-width="5"/>' for j in range(6))}</g>
        </g>
        <rect x="{px0}" y="{py0}" width="{pw}" height="{ph}" rx="26" fill="none" stroke="{C['ink']}" stroke-width="8"/>
      </svg>
      <div class="stamp" id="e2-stamp" style="left:170px;top:985px;font-size:52px">BRIGHT AT MIDNIGHT</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e2-cam', {{ x: 1250 }}, {{ x: 0, duration: 0.42, ease: 'expo.out' }}, 0);
    tl.fromTo('#e2-tag', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, 0.15);
    tl.fromTo('#e2-date', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15 }}, {L(sid, tn) - .05:.3f});
    wordsIn('#e2-w0', {L(sid, tsk) - .05:.3f}); wordsIn('#e2-w1', {L(sid, tov):.3f}); wordsIn('#e2-w2', {L(sid, teu) - .05:.3f}); wordsIn('#e2-w3', {L(sid, tgl) - .05:.3f});
    tl.fromTo('#e2-stars', {{ opacity: 1 }}, {{ opacity: 0.15, duration: 1.0, ease: 'power2.inOut' }}, {L(sid, tsk):.3f});
    tl.fromTo('#e2-glow', {{ opacity: 0 }}, {{ opacity: 1, duration: 1.0, ease: 'power2.inOut' }}, {L(sid, tsk):.3f});
    slam('#e2-stamp', {L(sid, stamps()[2]):.3f}, -5); shake('#e2-cam', {L(sid, stamps()[2]):.3f}, 10);
    tl.fromTo('#e2-paper', {{ y: 170 }}, {{ y: 0, duration: 0.5, ease: 'expo.out' }}, {L(sid, trd) - .25:.3f});
    // colour flood: the ground turns to night while the window holds; exhibit 3 opens on ink
    tl.to('#e2-flood', {{ opacity: 1, duration: 0.4, ease: 'power2.inOut' }}, {t_flood:.3f});
    tl.to('#e2-head .w, #e2-tag, #e2-num, #e2-stamp', {{ opacity: 0, duration: 0.25, ease: 'power3.in' }}, {t_flood:.3f});
    tl.to('#e2-cam svg', {{ opacity: 0, filter: 'blur(8px)', duration: 0.16, ease: 'power3.in' }}, {D - 0.17:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 3: no crater, no rock, nothing
def build_ex3():
    sid = 'ex3'
    gy = 800; cx = 540
    bowl = f'M{cx - 230},{gy} C{cx - 170},{gy + 190} {cx + 170},{gy + 190} {cx + 230},{gy}'
    tno = W('v4', 'no'); tcr = W('v4', 'crater'); tno2 = W('v4', 'no', 1); trk = W('v4', 'rock'); tnt = W('v4', 'nothing')
    body = f"""
    <div class="bg inkbg"></div>
    <div id="e3-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e3-num" style="left:330px;top:120px;opacity:.4">03</div>
      <div class="tag mono" id="e3-tag" style="color:{C['brass']}">EXHIBIT 03 · THE SITE</div>
      <div class="head" id="e3-head" style="top:345px;font-size:92px;color:{C['cream']}">
        <div class="w" id="e3-l0">No crater.</div><div class="w" id="e3-l1">No rock.</div><div class="w" id="e3-l2" style="color:{C['red']}">Nothing.</div></div>
      <svg width="1080" height="1920">
        <rect x="100" y="{gy}" width="880" height="230" fill="{C['ink2']}"/>
        <line x1="100" y1="{gy}" x2="980" y2="{gy}" stroke="{C['cream']}" stroke-width="6"/>
        {''.join(f'<line x1="{120 + j * 44}" y1="{gy + 26}" x2="{150 + j * 44}" y2="{gy + 56}" stroke="{C["cream"]}" stroke-width="3" opacity=".25"/>' for j in range(20))}
        <path id="e3-bowl" d="{bowl}" fill="none" stroke="{C['cream']}" stroke-width="5" stroke-dasharray="14 12" pathLength="1000" opacity=".8"/>
        <text x="{cx}" y="{gy + 120}" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="96" fill="{C['cream']}" id="e3-exp" opacity="0">?</text>
        <g id="e3-x" opacity="0" stroke="{C['red']}" stroke-width="14" stroke-linecap="round">
          <line id="e3-x1" x1="{cx - 90}" y1="{gy + 30}" x2="{cx + 90}" y2="{gy + 150}"/><line id="e3-x2" x1="{cx + 90}" y1="{gy + 30}" x2="{cx - 90}" y2="{gy + 150}"/></g>
      </svg>
      <div class="stamp light" id="e3-stamp" style="left:440px;top:880px;background:{C['ink']}">NO IMPACT</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e3-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15 }}, 0.12);
    tl.fromTo('#e3-num', {{ opacity: 0, x: 60 }}, {{ opacity: .4, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.05);
    // where a crater should be: draw the missing bowl, then strike it out
    tl.fromTo('#e3-bowl', {{ strokeDashoffset: 1000, strokeDasharray: '1000 1000' }}, {{ strokeDashoffset: 0, duration: 0.7, ease: 'power2.inOut' }}, 0.2);
    tl.fromTo('#e3-exp', {{ opacity: 0 }}, {{ opacity: .8, duration: 0.2 }}, 0.6);
    wordsIn('#e3-l0', {L(sid, tno) - .05:.3f});
    tl.fromTo('#e3-x1', {{ attr: {{ x2: {cx - 90}, y2: {gy + 30} }} }}, {{ attr: {{ x2: {cx + 90}, y2: {gy + 150} }}, duration: 0.14, ease: 'power3.out' }}, {L(sid, tcr):.3f});
    tl.fromTo('#e3-x2', {{ attr: {{ x2: {cx + 90}, y2: {gy + 30} }} }}, {{ attr: {{ x2: {cx - 90}, y2: {gy + 150} }}, duration: 0.14, ease: 'power3.out' }}, {L(sid, tcr) + .12:.3f});
    tl.to('#e3-exp', {{ opacity: 0, duration: 0.15 }}, {L(sid, tcr):.3f});
    tl.fromTo('#e3-x', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.01 }}, {L(sid, tcr):.3f});
    wordsIn('#e3-l1', {L(sid, tno2) - .05:.3f});
    slam('#e3-stamp', {L(sid, stamps()[3]):.3f}, 6); shake('#e3-cam', {L(sid, stamps()[3]):.3f}, 10);
    wordsIn('#e3-l2', {L(sid, tnt) - .05:.3f});
"""
    return scene(sid, body, script)

if __name__ == '__main__':
    write(HERE, dict(hook=build_hook, ex1=build_ex1, ex2=build_ex2, ex3=build_ex3))
