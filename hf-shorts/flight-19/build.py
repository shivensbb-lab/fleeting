"""Flight 19 (1945) cold case as a HyperFrames short: case-specific scenes on the shared engine.
usage: python3 build.py   (writes index.html and compositions/*.html)
Facts (US Navy Board of Investigation, 1946): 5 Dec 1945, five TBM Avengers, 14 airmen, training flight from NAS Fort Lauderdale;
flight leader Lt Charles Taylor radioed that both his compasses were out and believed he was over the Florida Keys; the flight
was most likely over the Bahamas; a PBM Mariner with 13 crew sent to search was lost the same evening (SS Gaines Mills reported
flames); no wreckage of Flight 19 has been confirmed.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
from hfcase import *

init(os.path.join(HERE, '..', '..', 'cold-cases', 'flight-19'),
     dict(ink='#14213D', ink2='#24365E', paper='#ECE7DA', cream='#FAF7EF', brass='#F2B33D', blue='#2F6FA8', red='#D8442F'),
     'CASE No.1945-F19', 'Where did they go?',
     [('A', 'Ran out of fuel', 'DITCHED IN A ROUGH NIGHT SEA'),
      ('B', 'Flew off course', 'HE THOUGHT IT WAS THE GULF'),
      ('C', 'Something else', 'NO WRECKAGE EVER CONFIRMED')],
     iris_at=(690, 900), question_hi=['go?'], cap_size=42)

SEA = '#2F6A93'

def avenger(pid, x, y, s=1.0, col=None):
    """TBM Avenger-ish side view facing right"""
    col = col or C['ink']; S_ = lambda v: f'{v * s:.1f}'
    return (f'<g id="{pid}"><ellipse cx="{x}" cy="{y}" rx="{S_(48)}" ry="{S_(10)}" fill="{col}"/>'
            f'<path d="M{x - 40 * s:.1f},{y - 4 * s:.1f} L{x - 56 * s:.1f},{y - 26 * s:.1f} L{x - 44 * s:.1f},{y - 26 * s:.1f} L{x - 26 * s:.1f},{y - 6 * s:.1f} Z" fill="{col}"/>'
            f'<ellipse cx="{x + 4 * s:.1f}" cy="{y + 4 * s:.1f}" rx="{S_(30)}" ry="{S_(4)}" fill="{C["ink2"]}"/>'
            f'<ellipse cx="{x + 6 * s:.1f}" cy="{y - 9 * s:.1f}" rx="{S_(16)}" ry="{S_(7)}" fill="{C["blue"]}" opacity=".8"/>'
            f'<circle cx="{x + 48 * s:.1f}" cy="{y}" r="{S_(5)}" fill="{C["brass"]}"/></g>')

def waves(wid, y, amp, col, n=10, w=2200):
    pts = [f'M0,1920 L0,{y}']
    for i in range(n * 2 + 1):
        xx = w * i / (n * 2); pts.append(f'Q{xx - w / (n * 4):.1f},{y + (amp if i % 2 else -amp)} {xx:.1f},{y}')
    pts.append(f'L{w},1920 Z')
    return f'<path id="{wid}" d="{" ".join(pts)}" fill="{col}"/>'

# ---------------------------------------------------------------- hook: five bombers fly out and fade away
def build_hook():
    sid = 'hook'; D = S[sid][1]
    form = [(330, 800), (240, 740), (240, 860), (150, 680), (150, 920)]
    tv = W('v1', 'vanished'); t_out = D - 0.36
    body = f"""
    <div class="bg paper"></div>
    <div id="hk-cam" style="position:absolute;inset:0">
      <svg width="1080" height="1920">
        <g id="hk-sea">{waves('hk-w0', 990, 12, SEA)}</g>
        <g id="hk-fl">{''.join(avenger(f'hk-p{i}', x, y, 1.5) for i, (x, y) in enumerate(form))}</g>
        <circle id="hk-door" cx="560" cy="800" r="0" fill="{C['cream']}"/>
      </svg>
      <div class="tag mono" id="hk-tag">{K['case_no']} · <span style="color:{C['red']}">UNSOLVED</span></div>
      <div class="head" id="hk-title" style="top:340px;font-size:100px"><span class="w" id="hk-w0">5 bombers</span><br><span class="w" id="hk-w1" style="color:{C['red']}">vanished</span></div>
      <div class="stamp light" id="hk-stamp" style="left:560px;top:1010px;font-size:54px;background:{C['paper']}">1945</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#hk-fl', {{ x: 0 }}, {{ x: 420, duration: D, ease: 'none' }}, 0);
    tl.fromTo('#hk-sea', {{ x: 0 }}, {{ x: -260, duration: D, ease: 'none' }}, 0);
    slam('#hk-stamp', 0.9, -8); shake('#hk-cam', 0.9, 12);
    // on "vanished" the formation dissolves one plane at a time, back to front
    tl.to('#hk-p4, #hk-p3, #hk-p2, #hk-p1, #hk-p0', {{ opacity: 0, filter: 'blur(8px)', duration: 0.24, ease: 'power3.in', stagger: 0.1 }}, {tv - 0.1:.3f});
    tl.to('#hk-tag, #hk-title, #hk-stamp', {{ opacity: 0, filter: 'blur(10px)', duration: 0.18, ease: 'power3.in' }}, {t_out - 0.05:.3f});
    tl.to('#hk-door', {{ attr: {{ r: 1700 }}, duration: 0.34, ease: 'power3.in' }}, {t_out:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 1: both compasses out
def build_ex1():
    sid = 'ex1'; D = S[sid][1] - S[sid][0]
    cx, cy, R = 540, 820, 220
    tco = W('v2', 'compasses'); tfa = W('v2', 'failed'); tbo = W('v2', 'both')
    ticks = ''.join(f'<line x1="{cx + (R - (26 if k % 9 == 0 else 12)) * math.cos(k * math.pi / 18):.1f}" y1="{cy + (R - (26 if k % 9 == 0 else 12)) * math.sin(k * math.pi / 18):.1f}" '
                    f'x2="{cx + R * math.cos(k * math.pi / 18):.1f}" y2="{cy + R * math.sin(k * math.pi / 18):.1f}" stroke="{C["ink"]}" stroke-width="{5 if k % 9 == 0 else 3}"/>' for k in range(36))
    letters = ''.join(f'<text x="{cx + (R - 62) * math.cos(a):.1f}" y="{cy + (R - 62) * math.sin(a) + 16:.1f}" text-anchor="middle" font-family="Archivo Black" font-size="44" fill="{C["red"] if l == "N" else C["ink"]}">{l}</text>'
                      for l, a in (('N', -math.pi / 2), ('E', 0), ('S', math.pi / 2), ('W', math.pi)))
    # erratic swings, then the needle gives up
    kf = ', '.join(f'{{ rotation: {r}, duration: {d} }}' for r, d in ((40, .35), (-70, .3), (110, .4), (20, .25), (200, .45), (150, .3), (320, .5), (290, .3)))
    body = f"""
    <div class="bg" style="background:{C['cream']}"></div>
    <div id="e1-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e1-num" style="left:330px;top:120px">01</div>
      <div class="tag mono" id="e1-tag">EXHIBIT 01 · THE RADIO</div>
      <div class="head" id="e1-head" style="top:345px;font-size:96px"><span class="w" id="e1-w0">Compasses</span><br><span class="w" id="e1-w1" style="color:{C['red']}">failed</span></div>
      <svg width="1080" height="1920">
        <circle cx="{cx}" cy="{cy}" r="{R + 20}" fill="{C['paper']}" stroke="{C['ink']}" stroke-width="8"/>
        {ticks}{letters}
        <g id="e1-needle"><polygon points="{cx},{cy - R + 70} {cx + 22},{cy} {cx},{cy + R - 70} {cx - 22},{cy}" fill="{C['cream']}" stroke="{C['ink']}" stroke-width="4"/>
          <polygon points="{cx},{cy - R + 70} {cx + 22},{cy} {cx - 22},{cy}" fill="{C['red']}"/></g>
        <circle cx="{cx}" cy="{cy}" r="14" fill="{C['ink']}"/>
      </svg>
      <div class="stamp" id="e1-stamp" style="left:520px;top:975px;font-size:56px">BOTH OUT</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e1-num', {{ opacity: 0, x: 60 }}, {{ opacity: .55, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.02);
    tl.fromTo('#e1-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15 }}, 0.05);
    wordsIn('#e1-w0', {L(sid, tco) - .05:.3f}); wordsIn('#e1-w1', {L(sid, tfa) - .05:.3f});
    tl.fromTo('#e1-needle', {{ rotation: 0, svgOrigin: '{cx} {cy}' }}, {{ keyframes: [{kf}], ease: 'power2.inOut', svgOrigin: '{cx} {cy}' }}, 0.2);
    tl.to('#e1-needle', {{ rotation: 268, svgOrigin: '{cx} {cy}', duration: 0.9, ease: 'elastic.out(1, 0.3)' }}, {L(sid, tfa) - 0.1:.3f});
    slam('#e1-stamp', {L(sid, stamps()[1]):.3f}, -6); shake('#e1-cam', {L(sid, stamps()[1]):.3f}, 10);
    tl.to('#e1-cam', {{ x: -1250, duration: 0.3, ease: 'power3.in' }}, D - 0.3);
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 2: he thought it was the Keys
def build_ex2():
    sid = 'ex2'; D = S[sid][1] - S[sid][0]
    P = lambda lon, lat: (round(110 + (lon + 82.8) * 115, 1), round(580 + (28.4 - lat) * 115, 1))
    fl = [(-82.75, 28.4), (-82.8, 28.0), (-82.6, 27.5), (-82.25, 26.9), (-81.95, 26.45), (-81.75, 25.95), (-81.3, 25.35),
          (-80.9, 25.15), (-80.4, 25.2), (-80.15, 25.75), (-80.05, 26.5), (-80.1, 27.0), (-80.4, 27.7), (-80.65, 28.4), (-80.75, 28.4)]
    keys = [(-80.45, 25.1), (-80.75, 24.9), (-81.1, 24.72), (-81.5, 24.6), (-81.8, 24.55)]
    isl = [(-78.4, 26.62, .6, .12), (-77.15, 26.45, .25, .45), (-77.95, 24.5, .35, .55), (-77.4, 25.05, .12, .08), (-76.3, 25.2, .08, .45)]
    poly = ' '.join(f'{x},{y}' for x, y in map(lambda p: P(*p), fl))
    kpath = 'M' + ' L'.join(f'{x},{y}' for x, y in map(lambda p: P(*p), keys))
    isl_svg = ''.join(f'<ellipse cx="{P(lo, la)[0]}" cy="{P(lo, la)[1]}" rx="{rx * 115:.1f}" ry="{ry * 115:.1f}" fill="{C["paper"]}" stroke="{C["ink"]}" stroke-width="4"/>' for lo, la, rx, ry in isl)
    ftl = P(-80.14, 26.12); kc = P(-81.1, 24.75); bc = P(-77.9, 26.3)
    tth = W('v3', 'thought'); tfl = W('v3', 'florida'); tke = W('v3', 'keys'); tno = W('v3', 'not')
    body = f"""
    <div class="bg" style="background:#BFD6E2" id="e2-bg"></div>
    <div class="bg" id="e2-flood" style="background:{C['ink']};opacity:0"></div>
    <div id="e2-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e2-num" style="left:330px;top:120px;opacity:.5">02</div>
      <div class="tag mono" id="e2-tag">EXHIBIT 02 · WHERE WERE THEY?</div>
      <div class="head" id="e2-head" style="top:345px;font-size:96px"><span class="w" id="e2-w0">He thought:</span><br><span class="w" id="e2-w1" style="color:{C['red']}">the Keys</span></div>
      <svg width="1080" height="1920">
        <g id="e2-map">
          <polygon points="{poly}" fill="{C['paper']}" stroke="{C['ink']}" stroke-width="5" stroke-linejoin="round"/>
          <path d="{kpath}" fill="none" stroke="{C['ink']}" stroke-width="7" stroke-linecap="round" stroke-dasharray="8 10"/>
          {isl_svg}
          <circle cx="{ftl[0]}" cy="{ftl[1]}" r="10" fill="{C['ink']}"/>
          <text x="{ftl[0] - 18}" y="{ftl[1] + 8}" text-anchor="end" font-family="JetBrains Mono" font-weight="700" font-size="26" fill="{C['ink']}">FT LAUDERDALE</text>
          <text x="{bc[0] + 40}" y="{bc[1] - 70}" font-family="JetBrains Mono" font-weight="700" font-size="26" fill="{C['ink2']}">BAHAMAS</text>
        </g>
        <g id="e2-think"><circle cx="{kc[0]}" cy="{kc[1]}" r="62" fill="none" stroke="{C['red']}" stroke-width="7" stroke-dasharray="14 10"/>
          <text x="{kc[0]}" y="{kc[1] - 78}" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="26" fill="{C['red']}">HE THOUGHT</text></g>
        <g id="e2-real"><circle cx="{bc[0]}" cy="{bc[1]}" r="70" fill="{C['blue']}" opacity=".3" stroke="{C['blue']}" stroke-width="6"/>
          <text x="{bc[0]}" y="{bc[1] + 110}" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="26" fill="{C['blue']}">LIKELY HERE</text></g>
      </svg>
      <div class="stamp" id="e2-stamp" style="left:150px;top:680px;font-size:60px">WRONG</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e2-cam', {{ x: 1250 }}, {{ x: 0, duration: 0.42, ease: 'expo.out' }}, 0);
    tl.fromTo('#e2-tag', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, 0.15);
    tl.fromTo('#e2-map', {{ scale: 1.08, transformOrigin: '50% 60%' }}, {{ scale: 1, transformOrigin: '50% 60%', duration: D, ease: 'power1.out' }}, 0);
    wordsIn('#e2-w0', {L(sid, tth) - .05:.3f}); wordsIn('#e2-w1', {L(sid, tke) - .05:.3f});
    tl.fromTo('#e2-think', {{ opacity: 0, scale: 1.6, transformOrigin: '50% 50%' }}, {{ opacity: 1, scale: 1, transformOrigin: '50% 50%', duration: 0.4, ease: 'expo.out' }}, {L(sid, tfl) - 0.05:.3f});
    slam('#e2-stamp', {L(sid, stamps()[2]):.3f}, -6); shake('#e2-cam', {L(sid, stamps()[2]):.3f}, 10);
    tl.fromTo('#e2-real', {{ opacity: 0, scale: 0.4, transformOrigin: '50% 50%' }}, {{ opacity: 1, scale: 1, transformOrigin: '50% 50%', duration: 0.45, ease: 'back.out(1.8)' }}, {L(sid, tno) - 0.1:.3f});
    tl.to('#e2-flood', {{ opacity: 1, duration: 0.4, ease: 'power2.inOut' }}, {D - 0.42:.3f});
    tl.to('#e2-head .w, #e2-tag, #e2-num, #e2-stamp', {{ opacity: 0, duration: 0.25, ease: 'power3.in' }}, {D - 0.42:.3f});
    tl.to('#e2-cam svg', {{ opacity: 0, filter: 'blur(8px)', duration: 0.16, ease: 'power3.in' }}, {D - 0.17:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 3: the rescue plane vanished too
def build_ex3():
    sid = 'ex3'
    t13 = W('v4', '13'); tva = W('v4', 'vanished'); tfi = W('v4', 'find')
    px, py = 0, 760
    mariner = (f'<path d="M{px - 70},{py} Q{px},{py - 24} {px + 80},{py - 6} Q{px + 92},{py + 4} {px + 70},{py + 14} L{px - 60},{py + 12} Z" fill="{C["cream"]}"/>'
               f'<path d="M{px - 110},{py - 34} L{px - 30},{py - 18} L{px + 30},{py - 18} L{px + 110},{py - 34} L{px + 108},{py - 26} L{px + 28},{py - 10} L{px - 28},{py - 10} L{px - 108},{py - 26} Z" fill="{C["cream"]}" opacity=".9"/>'
               f'<path d="M{px - 62},{py - 2} L{px - 84},{py - 34} L{px - 70},{py - 34} L{px - 48},{py - 4} Z" fill="{C["cream"]}"/>')
    body = f"""
    <div class="bg inkbg"></div>
    <div id="e3-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e3-num" style="left:330px;top:120px;opacity:.4">03</div>
      <div class="tag mono" id="e3-tag" style="color:{C['brass']}">EXHIBIT 03 · THE SEARCH</div>
      <div class="head" id="e3-head" style="top:345px;font-size:96px;color:{C['cream']}"><span class="w" id="e3-w0" style="color:{C['brass']}">13 more men</span><br><span class="w" id="e3-w1" style="color:{C['red']}">vanished too</span></div>
      <svg width="1080" height="1920">
        <g id="e3-sea">{waves('e3-w0', 1000, 12, '#1D3A5C')}</g>
        <g id="e3-ship"><path d="M840,996 L960,996 L948,1012 L852,1012 Z" fill="#0E1830"/><rect x="880" y="976" width="34" height="20" fill="#0E1830"/></g>
        <g id="e3-pbm">{mariner}</g>
        <circle id="e3-flash" cx="620" cy="770" r="10" fill="{C['brass']}" opacity="0"/>
      </svg>
      <div class="mono" id="e3-note" style="position:absolute;left:120px;top:1040px;font-size:28px;color:{C['brass']};opacity:0">A PASSING SHIP REPORTED FLAMES</div>
      <div class="stamp light" id="e3-stamp" style="left:520px;top:850px;background:{C['ink']}">MISSING</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e3-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15 }}, 0.12);
    tl.fromTo('#e3-num', {{ opacity: 0, x: 60 }}, {{ opacity: .4, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.05);
    tl.fromTo('#e3-sea', {{ x: 0 }}, {{ x: -220, duration: 5, ease: 'none' }}, 0);
    // the flying boat crosses the night sky out to sea; at "vanished" a flash, and it is gone
    tl.fromTo('#e3-pbm', {{ x: 0 }}, {{ x: 620, duration: {L(sid, tva) - 0.1:.2f}, ease: 'none' }}, 0.1);
    wordsIn('#e3-w0', {L(sid, t13) - .1:.3f}); wordsIn('#e3-w1', {L(sid, tva) - .05:.3f});
    slam('#e3-stamp', {L(sid, stamps()[3]):.3f}, 6); shake('#e3-cam', {L(sid, stamps()[3]):.3f}, 10);
    tl.fromTo('#e3-flash', {{ attr: {{ r: 10 }}, opacity: 1 }}, {{ attr: {{ r: 160 }}, opacity: 0, duration: 0.6, ease: 'expo.out', immediateRender: false }}, {L(sid, tva) + 0.05:.3f});
    tl.to('#e3-pbm', {{ opacity: 0, duration: 0.08 }}, {L(sid, tva) + 0.05:.3f});
    tl.fromTo('#e3-note', {{ opacity: 0, filter: 'blur(8px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.2, ease: 'power4.out' }}, {L(sid, tva) + 0.35:.3f});
"""
    return scene(sid, body, script)

if __name__ == '__main__':
    write(HERE, dict(hook=build_hook, ex1=build_ex1, ex2=build_ex2, ex3=build_ex3))
