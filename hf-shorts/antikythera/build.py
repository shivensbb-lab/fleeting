"""Antikythera mechanism cold case as a HyperFrames short: case-specific scenes on the shared engine.
usage: python3 build.py   (writes index.html and compositions/*.html)
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
from hfcase import *

init(os.path.join(HERE, '..', '..', 'cold-cases', 'antikythera'),
     dict(ink='#123238', ink2='#1E4C54', paper='#EFEBDD', cream='#FBF7EA', brass='#D9A441', blue='#3F8FB5', red='#E0533A'),
     'CASE No.0100BC-AM', 'Who built it?',
     [('A', 'Archimedes', 'CICERO: BUILT A SKY GLOBE'),
      ('B', 'Hipparchus', "WORKED OUT THE MOON'S PATH"),
      ('C', 'Unknown genius', 'NAME LOST TO HISTORY')],
     iris_at=(700, 450), question_hi=['it?'])

def build_hook():
    sid = 'hook'; D = S[sid][1]
    g1, r1 = gear('hk-g1', 540, 860, 28)            # big centre gear: its hub carries us into exhibit 1
    phi2 = 20; n2 = 16; r2 = 9 * n2 / 2; c2 = (540 + (r1 + r2) * math.cos(math.radians(phi2)), 860 + (r1 + r2) * math.sin(math.radians(phi2)))
    g2, _ = gear('hk-g2', round(c2[0], 1), round(c2[1], 1), n2, fill=C['blue'])
    phi3 = 165; n3 = 14; r3 = 9 * n3 / 2; c3 = (540 + (r1 + r3) * math.cos(math.radians(phi3)), 860 + (r1 + r3) * math.sin(math.radians(phi3)))
    g3, _ = gear('hk-g3', round(c3[0], 1), round(c3[1], 1), n3)
    a0, a1 = 0, 70                                    # gear 1 turns 70 degrees over the scene
    t_2k = W('v1', '2'); t_out = D - 0.42
    body = f"""
    <div class="bg paper"></div>
    <div id="hk-cam" style="position:absolute;inset:0">
      <svg id="hk-svg" width="1080" height="1920">{g3}{g2}{g1}
        <circle id="hk-hub" cx="540" cy="860" r="23" fill="{C['cream']}"/></svg>
      <div class="tag mono" id="hk-tag">CASE No.0100BC-AM · <span style="color:{C['red']}">UNSOLVED</span></div>
      <div class="head" id="hk-title" style="top:340px;font-size:92px">{words_html('A computer in a shipwreck', prefix='hk-w', hi={'computer': C['red']})}</div>
      <div class="head" id="hk-big" style="top:345px;text-align:center">
        <div id="hk-2k" style="font-size:236px;line-height:.9;color:{C['red']}">2,000</div>
        <div id="hk-yo" class="mono" style="font-size:62px;margin-top:6px">YEARS OLD</div></div>
      <div class="stamp" id="hk-stamp" style="left:540px;top:1005px;font-size:54px">100 BC</div>
    </div>"""
    script = JS + f"""
    spin('#hk-g1', {a0}, {a1}, '540 860');
    spin('#hk-g2', {mesh(28, n2, phi2, a0):.2f}, {mesh(28, n2, phi2, a1):.2f}, '{c2[0]:.1f} {c2[1]:.1f}');
    spin('#hk-g3', {mesh(28, n3, phi3, a0):.2f}, {mesh(28, n3, phi3, a1):.2f}, '{c3[0]:.1f} {c3[1]:.1f}');
    slam('#hk-stamp', 0.9, -8); shake('#hk-cam', 0.9, 12);
    wordsOut('#hk-title .w', {t_2k - 0.3:.3f});
    tl.fromTo('#hk-2k', {{ opacity: 0, scale: 0.86, filter: 'blur(10px)' }}, {{ opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.32, ease: 'expo.out' }}, {t_2k:.3f});
    tl.fromTo('#hk-yo', {{ opacity: 0, filter: 'blur(8px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.18, ease: 'power4.out' }}, {W('v1', 'years'):.3f});
    // zoom through the hub of the big gear: its cream face becomes exhibit 1's ground
    tl.to('#hk-tag, #hk-big, #hk-stamp', {{ opacity: 0, filter: 'blur(10px)', duration: 0.18, ease: 'power3.in' }}, {t_out - 0.05:.3f});
    tl.to('#hk-svg', {{ scale: 7, transformOrigin: '540px 860px', duration: 0.24, ease: 'power3.in' }}, {t_out:.3f});
    tl.to('#hk-hub', {{ attr: {{ r: 360 }}, duration: 0.2, ease: 'power3.in' }}, {t_out + 0.2:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 1: 30 bronze gears, shoebox
def build_ex1():
    sid = 'ex1'; D = S[sid][1] - S[sid][0]
    n1, n2, n3 = 28, 16, 22; m = 9
    r1, r2, r3 = m * n1 / 2, m * n2 / 2, m * n3 / 2
    c1 = (470, 860)
    p2 = -20; c2 = (c1[0] + (r1 + r2) * math.cos(math.radians(p2)), c1[1] + (r1 + r2) * math.sin(math.radians(p2)))
    p3 = 160; c3 = (c1[0] + (r1 + r3) * math.cos(math.radians(p3)), c1[1] + (r1 + r3) * math.sin(math.radians(p3)))
    G1, _ = gear('e1-g1', *c1, n1); G2, _ = gear('e1-g2', round(c2[0], 1), round(c2[1], 1), n2, fill=C['blue'])
    G3, _ = gear('e1-g3', round(c3[0], 1), round(c3[1], 1), n3)
    a0, a1 = 0, 95
    t30 = W('v2', '30'); tbr = W('v2', 'bronze'); tge = W('v2', 'gears'); tbox = W('v2', 'shoebox')
    box = dict(x=100, y=690, w=880, h=410)
    perim = 2 * (box['w'] + box['h'])
    body = f"""
    <div class="bg" style="background:{C['cream']}"></div>
    <div id="e1-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e1-num" style="left:330px;top:120px">01</div>
      <div class="tag mono" id="e1-tag">EXHIBIT 01</div>
      <div class="head" id="e1-head" style="top:350px;font-size:112px"><span class="w" id="e1-w0" style="color:{C['red']}">~30</span> <span class="w" id="e1-w1">bronze</span> <span class="w" id="e1-w2">gears</span></div>
      <svg width="1080" height="1920">
        <rect id="e1-box" x="{box['x']}" y="{box['y']}" width="{box['w']}" height="{box['h']}" rx="18" fill="none" stroke="{C['ink']}" stroke-width="7" stroke-dasharray="{perim}" stroke-dashoffset="{perim}"/>
        {G3}{G2}{G1}</svg>
      <div class="stamp" id="e1-stamp" style="left:362px;top:985px;font-size:52px">SHOEBOX SIZE</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e1-num', {{ opacity: 0, x: 60 }}, {{ opacity: .55, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.02);
    tl.fromTo('#e1-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15, ease: 'power4.out' }}, 0.05);
    wordsIn('#e1-w0', {L(sid, t30) - .05:.3f}); wordsIn('#e1-w1', {L(sid, tbr) - .05:.3f}); wordsIn('#e1-w2', {L(sid, tge) - .05:.3f});
    spin('#e1-g1', {a0}, {a1}, '{c1[0]} {c1[1]}');
    spin('#e1-g2', {mesh(n1, n2, p2, a0):.2f}, {mesh(n1, n2, p2, a1):.2f}, '{c2[0]:.1f} {c2[1]:.1f}');
    spin('#e1-g3', {mesh(n1, n3, p3, a0):.2f}, {mesh(n1, n3, p3, a1):.2f}, '{c3[0]:.1f} {c3[1]:.1f}');
    // the train assembles gear by gear on the spoken numbers
    tl.fromTo('#e1-g1-pop', {{ scale: 0.4, opacity: 0, svgOrigin: '{c1[0]} {c1[1]}' }}, {{ scale: 1, opacity: 1, svgOrigin: '{c1[0]} {c1[1]}', duration: 0.5, ease: 'back.out(1.5)' }}, 0.12);
    tl.fromTo('#e1-g2-pop', {{ scale: 0.4, opacity: 0, svgOrigin: '{c2[0]:.1f} {c2[1]:.1f}' }}, {{ scale: 1, opacity: 1, svgOrigin: '{c2[0]:.1f} {c2[1]:.1f}', duration: 0.5, ease: 'back.out(1.5)' }}, {L(sid, tbr) - .1:.3f});
    tl.fromTo('#e1-g3-pop', {{ scale: 0.4, opacity: 0, svgOrigin: '{c3[0]:.1f} {c3[1]:.1f}' }}, {{ scale: 1, opacity: 1, svgOrigin: '{c3[0]:.1f} {c3[1]:.1f}', duration: 0.5, ease: 'back.out(1.5)' }}, {L(sid, tge) - .1:.3f});
    // the case draws itself round the train, then the stamp lands on it
    tl.to('#e1-box', {{ strokeDashoffset: 0, duration: 0.8, ease: 'power2.inOut' }}, {L(sid, tbox) - 1.1:.3f});
    slam('#e1-stamp', {L(sid, stamps()[1]):.3f}, -6); shake('#e1-cam', {L(sid, stamps()[1]):.3f}, 10);
    // whip left into exhibit 2
    tl.to('#e1-cam', {{ x: -1250, duration: 0.3, ease: 'power3.in' }}, D - 0.3);
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 2: sun, moon, eclipses
def build_ex2():
    sid = 'ex2'; D = S[sid][1] - S[sid][0]
    cx, cy, R = 540, 830, 240
    tsun, tmoon, tecl = W('v3', 'sun'), W('v3', 'moon'), W('v3', 'eclipses')
    ticks = ''.join(
        f'<line x1="{cx + (R - (26 if k % 6 == 0 else 14)) * math.cos(k * math.pi / 36):.1f}" y1="{cy + (R - (26 if k % 6 == 0 else 14)) * math.sin(k * math.pi / 36):.1f}" '
        f'x2="{cx + R * math.cos(k * math.pi / 36):.1f}" y2="{cy + R * math.sin(k * math.pi / 36):.1f}" stroke="{C["ink"]}" stroke-width="{5 if k % 6 == 0 else 3}"/>' for k in range(72))
    # pointers meet straight up (-90 deg) at the word "eclipses"; the moon laps ~13.4 times as fast as the sun
    le = L(sid, tecl); sun_rate = 9; moon_rate = sun_rate * 13.37
    s0, s1 = -sun_rate * le, sun_rate * (D - le); m0, m1 = -moon_rate * le, moon_rate * (D - le)
    t_flood = D - 0.42
    body = f"""
    <div class="bg paper" id="e2-bg"></div>
    <div class="bg" id="e2-flood" style="background:{C['ink']};opacity:0"></div>
    <div id="e2-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e2-num" style="left:330px;top:120px">02</div>
      <div class="tag mono" id="e2-tag">EXHIBIT 02</div>
      <div class="head" id="e2-head" style="top:345px;font-size:78px"><span class="w" id="e2-w0">Sun</span><span class="w" id="e2-d0" style="color:{C['brass']}">·</span><span class="w" id="e2-w1">moon</span><span class="w" id="e2-d1" style="color:{C['brass']}">·</span><span class="w" id="e2-w2" style="color:{C['red']}">eclipses</span></div>
      <svg width="1080" height="1920" id="e2-svg">
        <g id="e2-dial">
          <circle cx="{cx}" cy="{cy}" r="{R + 22}" fill="{C['cream']}" stroke="{C['ink']}" stroke-width="8"/>
          <g id="e2-ring">{ticks}</g>
          <circle cx="{cx}" cy="{cy}" r="{R - 70}" fill="none" stroke="{C['ink']}" stroke-width="3" stroke-dasharray="6 10"/>
          <g id="e2-sunp"><line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - R + 50}" stroke="{C['ink']}" stroke-width="9" stroke-linecap="round"/>
            <circle cx="{cx}" cy="{cy - R + 50}" r="34" fill="{C['brass']}" stroke="{C['ink']}" stroke-width="5"/></g>
          <g id="e2-moonp"><line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - R + 120}" stroke="{C['ink']}" stroke-width="7" stroke-linecap="round"/>
            <circle cx="{cx}" cy="{cy - R + 120}" r="24" fill="{C['ink2']}" stroke="{C['cream']}" stroke-width="4"/></g>
          <circle cx="{cx}" cy="{cy}" r="20" fill="{C['ink']}"/>
        </g>
        <g id="e2-ecl" opacity="0">
          <circle id="e2-corona" cx="{cx}" cy="{cy}" r="150" fill="none" stroke="{C['brass']}" stroke-width="16"/>
          <circle cx="{cx}" cy="{cy}" r="128" fill="{C['brass']}"/>
          <circle id="e2-moon" cx="{cx}" cy="{cy}" r="130" fill="{C['ink']}"/>
        </g>
      </svg>
    </div>"""
    script = JS + f"""
    // the whip lands from the right, blurred by the render-time motion blur
    tl.fromTo('#e2-cam', {{ x: 1250 }}, {{ x: 0, duration: 0.42, ease: 'expo.out' }}, 0);
    tl.fromTo('#e2-tag', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, 0.15);
    wordsIn('#e2-w0', {L(sid, tsun) - .05:.3f}); wordsIn('#e2-d0, #e2-w1', {L(sid, tmoon) - .08:.3f}, .05); wordsIn('#e2-d1, #e2-w2', {L(sid, tecl) - .08:.3f}, .05);
    spin('#e2-ring', 0, -14, '{cx} {cy}');
    spin('#e2-sunp', {s0:.2f}, {s1:.2f}, '{cx} {cy}');
    spin('#e2-moonp', {m0:.2f}, {m1:.2f}, '{cx} {cy}');
    // at alignment the dial gives way to the eclipse itself
    tl.to('#e2-dial', {{ opacity: 0, scale: 0.8, svgOrigin: '{cx} {cy}', filter: 'blur(6px)', duration: 0.25, ease: 'power3.in' }}, {le + 0.15:.3f});
    tl.fromTo('#e2-ecl', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2, ease: 'power2.out' }}, {le + 0.25:.3f});
    tl.fromTo('#e2-moon', {{ attr: {{ cx: {cx - 330} }} }}, {{ attr: {{ cx: {cx} }}, duration: 0.75, ease: 'power2.inOut' }}, {le + 0.25:.3f});
    tl.fromTo('#e2-corona', {{ attr: {{ r: 128 }}, opacity: 0 }}, {{ attr: {{ r: 158 }}, opacity: 1, duration: 0.35, ease: 'expo.out' }}, {le + 0.95:.3f});
    // colour flood: the ground turns to ink while the eclipse holds; exhibit 3 opens on ink
    tl.to('#e2-flood', {{ opacity: 1, duration: 0.4, ease: 'power2.inOut' }}, {t_flood:.3f});
    tl.to('#e2-head .w, #e2-tag, #e2-num', {{ opacity: 0, duration: 0.25, ease: 'power3.in' }}, {t_flood:.3f});
    tl.to('#e2-ecl', {{ opacity: 0, filter: 'blur(8px)', duration: 0.16, ease: 'power3.in' }}, {D - 0.17:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 3: 1,000 years ahead
def build_ex3():
    sid = 'ex3'; D = S[sid][1] - S[sid][0]
    tth = W('v4', 'thousand'); t_stamp = L(sid, stamps()[2])
    x = 200; y0, y1 = 560, 1000
    body = f"""
    <div class="bg inkbg"></div>
    <div id="e3-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e3-num" style="left:330px;top:120px;opacity:.4">03</div>
      <div class="tag mono" id="e3-tag" style="color:{C['brass']}">EXHIBIT 03</div>
      <svg width="1080" height="1920">
        <line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" stroke="{C['cream']}" stroke-width="4" stroke-dasharray="4 12" opacity=".35"/>
        <line id="e3-bar" x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" stroke="{C['brass']}" stroke-width="12" stroke-linecap="round"/>
        <circle id="e3-top" cx="{x}" cy="{y0}" r="24" fill="{C['brass']}"/>
        <circle id="e3-bot" cx="{x}" cy="{y1}" r="24" fill="{C['cream']}"/>
      </svg>
      <div class="mono" id="e3-l0" style="position:absolute;left:{x + 50}px;top:{y0 - 26}px;font-size:40px;color:{C['brass']}">100 BC · THE MECHANISM</div>
      <div class="mono" id="e3-l1" style="position:absolute;left:{x + 50}px;top:{y1 - 26}px;font-size:40px;color:{C['cream']};width:560px;line-height:1.2">AD 1300s · EUROPE'S<br>ASTRONOMICAL CLOCKS</div>
      <div id="e3-count" style="position:absolute;left:{x + 50}px;top:{(y0 + y1) / 2 - 110}px;font-size:130px;color:{C['cream']};line-height:1"><span id="e3-n">0</span><span id="e3-plus" style="color:{C['red']}">+</span></div>
      <div class="mono" id="e3-yrs" style="position:absolute;left:{x + 56}px;top:{(y0 + y1) / 2 + 40}px;font-size:36px;color:{C['cream']}">YEARS WITH NOTHING LIKE IT</div>
      <div class="stamp light" id="e3-stamp" style="left:420px;top:405px;background:{C['ink']}">NO EQUAL</div>
    </div>"""
    script = JS + f"""
    const n = document.querySelector('#e3-n'); const cnt = {{ v: 0 }};
    tl.fromTo('#e3-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15 }}, 0.12);
    tl.fromTo('#e3-num', {{ opacity: 0, x: 60 }}, {{ opacity: .4, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.05);
    tl.fromTo('#e3-top', {{ scale: 0, svgOrigin: '{x} {y0}' }}, {{ scale: 1, svgOrigin: '{x} {y0}', duration: 0.4, ease: 'back.out(2)' }}, 0.25);
    tl.fromTo('#e3-l0', {{ opacity: 0, filter: 'blur(8px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.16, ease: 'power4.out' }}, 0.35);
    tl.fromTo('#e3-bar', {{ attr: {{ y2: {y0} }} }}, {{ attr: {{ y2: {y1} }}, duration: 1.45, ease: 'power2.inOut' }}, 0.5);
    tl.fromTo(cnt, {{ v: 0 }}, {{ v: 1000, duration: 1.45, ease: 'power2.inOut', onUpdate: () => {{ n.textContent = Math.round(cnt.v / 10) * 10 >= 1000 ? '1,000' : String(Math.round(cnt.v / 10) * 10); }} }}, 0.5);
    tl.fromTo('#e3-count', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, 0.5);
    tl.fromTo('#e3-yrs', {{ opacity: 0, filter: 'blur(8px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.16, ease: 'power4.out' }}, 0.8);
    tl.fromTo('#e3-bot', {{ scale: 0, svgOrigin: '{x} {y1}' }}, {{ scale: 1, svgOrigin: '{x} {y1}', duration: 0.4, ease: 'back.out(2)' }}, 1.9);
    tl.fromTo('#e3-l1', {{ opacity: 0, filter: 'blur(8px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.16, ease: 'power4.out' }}, 1.98);
    tl.fromTo('#e3-plus', {{ opacity: 0, scale: 0.3 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: 'back.out(2.2)' }}, {L(sid, tth) - .1:.3f});
    slam('#e3-stamp', {t_stamp:.3f}, 7); shake('#e3-cam', {t_stamp:.3f}, 10);
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- verdict: who built it?

if __name__ == '__main__':
    write(HERE, dict(hook=build_hook, ex1=build_ex1, ex2=build_ex2, ex3=build_ex3))
