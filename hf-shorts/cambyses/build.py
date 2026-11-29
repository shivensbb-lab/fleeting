"""Cambyses' lost army cold case as a HyperFrames short: case-specific scenes on the shared engine.
usage: python3 build.py   (writes index.html and compositions/*.html)
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
from hfcase import *

init(os.path.join(HERE, '..', '..', 'cold-cases', 'cambyses'),
     dict(ink='#3A2412', ink2='#5A3A1E', paper='#F4E7CC', cream='#FFF5E0', brass='#E8B04A', blue='#2F7F9E', red='#D8432C'),
     'CASE No.0525BC-LA', 'What happened?',
     [('A', 'A sandstorm', "HERODOTUS'S VERSION"),
      ('B', 'A battle', 'MAYBE REBELS BEAT IT'),
      ('C', 'Never happened', 'A STORY, NOT A MARCH?')],
     iris_at=(640, 470), question_hi=['happened?'], cap_size=42)

SAND = '#E2C38D'

def rnd(i, k=0):
    x = math.sin(i * 12.9898 + k * 78.233) * 43758.5453
    return x - math.floor(x)

def dunes(did, y, amp, col, w=1080, phase=0.0):
    """filled dune band from y down to the bottom of the frame"""
    pts = [f'M0,1920 L0,{y + amp * math.sin(phase):.1f}']
    for i in range(1, 13):
        x = w * i / 12; pts.append(f'L{x:.1f},{y + amp * math.sin(phase + i * 0.9) + amp * .4 * math.sin(i * 2.3 + phase):.1f}')
    pts.append(f'L{w},1920 Z')
    return f'<path id="{did}" d="{" ".join(pts)}" fill="{col}"/>'

def soldier(x, y, s=1.0, col=None):
    """a tiny marching spearman: head, body, shield, spear"""
    col = col or C['ink']
    return (f'<circle cx="{x:.1f}" cy="{y - 34 * s:.1f}" r="{6 * s:.1f}" fill="{col}"/>'
            f'<rect x="{x - 5 * s:.1f}" y="{y - 27 * s:.1f}" width="{10 * s:.1f}" height="{27 * s:.1f}" rx="{3 * s:.1f}" fill="{col}"/>'
            f'<line x1="{x + 8 * s:.1f}" y1="{y + 2 * s:.1f}" x2="{x + 12 * s:.1f}" y2="{y - 58 * s:.1f}" stroke="{col}" stroke-width="{3 * s:.1f}"/>'
            f'<ellipse cx="{x - 7 * s:.1f}" cy="{y - 16 * s:.1f}" rx="{5 * s:.1f}" ry="{9 * s:.1f}" fill="{C["red"]}"/>')

def column(n, x0, gap, y, s, rows=2):
    return ''.join(soldier(x0 + i * gap + r * gap * .5, y + r * 16, s) for r in range(rows) for i in range(n))

# ---------------------------------------------------------------- hook: an army walks into the desert and is gone
def build_hook():
    sid = 'hook'; D = S[sid][1]
    tsol = W('v1', 'soldiers'); tvan = W('v1', 'vanished'); t_out = D - 0.38
    body = f"""
    <div class="bg paper"></div>
    <div id="hk-cam" style="position:absolute;inset:0">
      <svg width="1080" height="1920">
        <circle cx="850" cy="800" r="70" fill="{C['brass']}" opacity=".9"/>
        <defs><linearGradient id="hk-g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{SAND}" stop-opacity="0"/><stop offset=".35" stop-color="{SAND}" stop-opacity=".97"/><stop offset=".75" stop-color="{SAND}" stop-opacity=".97"/><stop offset="1" stop-color="{SAND}" stop-opacity="0"/></linearGradient>
          <linearGradient id="hk-gf" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{SAND}"/><stop offset=".85" stop-color="{SAND}"/><stop offset="1" stop-color="{SAND}" stop-opacity="0"/></linearGradient></defs>
        {dunes('hk-d0', 900, 26, SAND, phase=.4)}
        <g id="hk-army">{column(12, -40, 58, 960, 1.15)}</g>
        {dunes('hk-d1', 1000, 18, '#D2AE70', phase=1.7)}
        <rect id="hk-gust" x="-1100" y="560" width="1100" height="560" fill="url(#hk-g)"/>
        <rect id="hk-flood" x="-1300" y="0" width="1300" height="1920" fill="url(#hk-gf)"/>
      </svg>
      <div class="tag mono" id="hk-tag">{K['case_no']} · <span style="color:{C['red']}">UNSOLVED</span></div>
      <div class="head" id="hk-title" style="top:340px;font-size:118px;line-height:.92"><span class="w" id="hk-w0" style="color:{C['red']}">50,000</span><br><span class="w" id="hk-w1">soldiers</span></div>
      <div class="head" id="hk-van" style="top:600px;font-size:104px;color:{C['ink']};opacity:0">Vanished.</div>
      <div class="stamp" id="hk-stamp" style="left:560px;top:1030px;font-size:54px">525 BC</div>
    </div>"""
    script = JS + f"""
    // the column keeps marching right, at walking pace
    tl.fromTo('#hk-army', {{ x: 0 }}, {{ x: 210, duration: D, ease: 'none' }}, 0);
    slam('#hk-stamp', 0.9, -8); shake('#hk-cam', 0.9, 12);
    // a gust of sand crosses the frame; when it has passed, the army is gone
    tl.fromTo('#hk-gust', {{ x: 0 }}, {{ x: 2250, duration: 0.85, ease: 'power2.inOut' }}, {tvan - 0.45:.3f});
    tl.to('#hk-army', {{ opacity: 0, duration: 0.05 }}, {tvan - 0.05:.3f});
    tl.fromTo('#hk-van', {{ opacity: 0, filter: 'blur(10px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.25, ease: 'expo.out' }}, {tvan + 0.05:.3f});
    // sand flood: the next gust does not pass, it fills the frame and becomes exhibit 1's ground
    tl.to('#hk-tag, #hk-title, #hk-van, #hk-stamp', {{ opacity: 0, filter: 'blur(10px)', duration: 0.18, ease: 'power3.in' }}, {t_out:.3f});
    tl.fromTo('#hk-flood', {{ x: 0 }}, {{ x: 1300, duration: 0.36, ease: 'power3.in' }}, {t_out:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 1: sent toward Siwa
def build_ex1():
    sid = 'ex1'; D = S[sid][1] - S[sid][0]
    # schematic map, equal scale: x = 120 + (lon - 24.5) * 80, y = 560 + (31.6 - lat) * 80
    P = lambda lon, lat: (round(120 + (lon - 24.5) * 80, 1), round(560 + (31.6 - lat) * 80, 1))
    nile = [P(32.9, 24.8), P(32.6, 25.7), P(32.0, 26.6), P(31.6, 27.8), P(30.9, 29.0), P(31.2, 30.0)]
    coast = [P(24.5, 31.6), P(26.0, 31.4), P(27.6, 31.2), P(29.0, 30.9), P(30.2, 31.3), P(31.2, 31.5), P(32.3, 31.3)]
    thebes, kharga, siwa = P(32.6, 25.7), P(30.55, 25.45), P(25.5, 29.2)
    gap = (round(kharga[0] - (kharga[0] - siwa[0]) * .45, 1), round(kharga[1] - (kharga[1] - siwa[1]) * .45, 1))
    pl = lambda pts: 'M' + ' L'.join(f'{x},{y}' for x, y in pts)
    t25 = W('v2', '25'); tper = W('v2', 'persian'); toas = W('v2', 'oasis'); tegy = W('v2', 'egypt')
    lbl = lambda i, xy, txt, col, dx=18, dy=-14, anchor='start': f'<text id="e1-t{i}" x="{xy[0] + dx}" y="{xy[1] + dy}" text-anchor="{anchor}" font-family="JetBrains Mono" font-weight="700" font-size="30" fill="{col}">{txt}</text>'
    body = f"""
    <div class="bg" style="background:{SAND}"></div>
    <div id="e1-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e1-num" style="left:330px;top:120px">01</div>
      <div class="tag mono" id="e1-tag">EXHIBIT 01 · EGYPT</div>
      <div class="head" id="e1-head" style="top:345px;font-size:78px"><span class="w" id="e1-w0" style="color:{C['red']}">~525 BC</span><br><span class="w" id="e1-w1">a Persian</span> <span class="w" id="e1-w2">king</span></div>
      <svg width="1080" height="1920">
        <path d="{pl(coast)}" fill="none" stroke="{C['blue']}" stroke-width="5" stroke-linecap="round" opacity=".7"/>
        <path id="e1-nile" d="{pl(nile)}" fill="none" stroke="{C['blue']}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" pathLength="1"/>
        <text x="{nile[3][0] + 18}" y="{nile[3][1]}" font-family="JetBrains Mono" font-weight="700" font-size="26" fill="{C['blue']}">NILE</text>
        <path id="e1-route" d="{pl([thebes, kharga, gap])}" fill="none" stroke="{C['red']}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 0" pathLength="1"/>
        <path id="e1-rest" d="{pl([gap, siwa])}" fill="none" stroke="{C['ink']}" stroke-width="5" stroke-dasharray="10 14" opacity="0"/>
        <circle cx="{thebes[0]}" cy="{thebes[1]}" r="14" fill="{C['ink']}"/>{lbl(0, thebes, 'THEBES', C['ink'], 22, -16)}
        <circle id="e1-k" cx="{kharga[0]}" cy="{kharga[1]}" r="12" fill="{C['ink']}" opacity="0"/>{lbl(1, kharga, 'OASIS', C['ink'], 0, 46, 'middle')}
        <circle cx="{siwa[0]}" cy="{siwa[1]}" r="14" fill="{C['ink']}"/>{lbl(2, siwa, 'SIWA', C['ink'], 0, -24, 'middle')}
        <text id="e1-q" x="{gap[0]}" y="{gap[1] + 20}" text-anchor="middle" font-family="Archivo Black" font-size="64" fill="{C['red']}" opacity="0">?</text>
      </svg>
      <div class="stamp" id="e1-stamp" style="left:500px;top:640px;font-size:56px">TO SIWA</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e1-num', {{ opacity: 0, x: 60 }}, {{ opacity: .55, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.02);
    tl.fromTo('#e1-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15, ease: 'power4.out' }}, 0.05);
    tl.fromTo('#e1-nile', {{ strokeDasharray: '0 1' }}, {{ strokeDasharray: '1 0', duration: 0.9, ease: 'power2.inOut' }}, 0.1);
    wordsIn('#e1-w0', {L(sid, t25) - .05:.3f}); wordsIn('#e1-w1', {L(sid, tper) - .1:.3f}); wordsIn('#e1-w2', {L(sid, W('v2', 'king')) - .05:.3f});
    slam('#e1-stamp', {L(sid, stamps()[1]):.3f}, -6); shake('#e1-cam', {L(sid, stamps()[1]):.3f}, 10);
    // the march: out of Thebes, through the oasis, then the line just stops
    tl.fromTo('#e1-route', {{ strokeDasharray: '0 1' }}, {{ strokeDasharray: '1 0', duration: 1.5, ease: 'power1.inOut' }}, {L(sid, toas) - 0.9:.3f});
    tl.fromTo('#e1-k', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, {L(sid, toas) - 0.25:.3f});
    tl.fromTo('#e1-rest', {{ opacity: 0 }}, {{ opacity: .6, duration: 0.3 }}, {L(sid, toas) + 0.6:.3f});
    tl.fromTo('#e1-q', {{ opacity: 0, scale: 0.3, transformOrigin: '50% 50%' }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: 'back.out(2.2)' }}, {L(sid, toas) + 0.6:.3f});
    tl.to('#e1-cam', {{ x: -1250, duration: 0.3, ease: 'power3.in' }}, D - 0.3);
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 2: Herodotus' sandstorm
def build_ex2():
    sid = 'ex2'; D = S[sid][1] - S[sid][0]
    the = W('v3', 'herodotus'); tss = W('v3', 'sandstorm'); tbu = W('v3', 'buried')
    body = f"""
    <div class="bg paper"></div>
    <div id="e2-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e2-num" style="left:330px;top:120px">02</div>
      <div class="tag mono" id="e2-tag">EXHIBIT 02 · <span id="e2-src">HERODOTUS, c. 430 BC</span></div>
      <div class="head" id="e2-head" style="top:345px;font-size:88px"><span class="w" id="e2-w0" style="color:{C['red']}">A sandstorm</span><br><span class="w" id="e2-w1">buried</span> <span class="w" id="e2-w2">them</span></div>
      <svg width="1080" height="1920">
        <defs><clipPath id="e2-clip"><rect x="100" y="600" width="880" height="470" rx="26"/></clipPath>
          <linearGradient id="e2-g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#B98B4C" stop-opacity=".95"/><stop offset=".7" stop-color="{SAND}" stop-opacity=".9"/><stop offset="1" stop-color="{SAND}" stop-opacity="0"/></linearGradient></defs>
        <g clip-path="url(#e2-clip)">
          <rect x="100" y="600" width="880" height="470" fill="#F7D9A0"/>
          {dunes('e2-d0', 900, 22, SAND, phase=.9)}
          <g id="e2-army">{column(11, 150, 62, 965, 1.05)}</g>
          <g id="e2-bury">{dunes('e2-d1', 1110, 30, '#D2AE70', phase=2.1)}</g>
          <rect id="e2-storm" x="-900" y="600" width="900" height="470" fill="url(#e2-g)"/>
        </g>
        <rect x="100" y="600" width="880" height="470" rx="26" fill="none" stroke="{C['ink']}" stroke-width="8"/>
      </svg>
      <div id="e2-door" style="position:absolute;left:540px;top:835px;width:10px;height:10px;margin:-5px 0 0 -5px;border-radius:50%;background:{C['ink']};opacity:0"></div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e2-cam', {{ x: 1250 }}, {{ x: 0, duration: 0.42, ease: 'expo.out' }}, 0);
    tl.fromTo('#e2-tag', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, 0.15);
    tl.fromTo('#e2-src', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15 }}, {L(sid, the) - .05:.3f});
    tl.fromTo('#e2-army', {{ x: 0 }}, {{ x: 120, duration: D, ease: 'none' }}, 0);
    wordsIn('#e2-w0', {L(sid, tss) - .05:.3f}); wordsIn('#e2-w1', {L(sid, tbu) - .05:.3f}); wordsIn('#e2-w2', {L(sid, W('v3', 'them')) - .05:.3f});
    // the storm wall rolls in from the left; behind it the sand rises over the column
    tl.fromTo('#e2-storm', {{ x: 0 }}, {{ x: 1900, duration: 1.4, ease: 'power1.inOut' }}, {L(sid, tss) - 0.3:.3f});
    tl.fromTo('#e2-bury', {{ y: 0 }}, {{ y: -190, duration: 1.0, ease: 'power2.inOut' }}, {L(sid, tss) + 0.05:.3f});
    // zoom through the buried column into the dark of exhibit 3
    tl.to('#e2-head .w, #e2-tag, #e2-num', {{ opacity: 0, filter: 'blur(8px)', duration: 0.18, ease: 'power3.in' }}, {D - 0.4:.3f});
    tl.fromTo('#e2-door', {{ opacity: 1, scale: 1 }}, {{ opacity: 1, scale: 260, duration: 0.36, ease: 'power3.in', immediateRender: false }}, {D - 0.37:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 3: no trace, ever
def build_ex3():
    sid = 'ex3'
    tno = W('v4', 'no'); ttr = W('v4', 'trace'); tev = W('v4', 'ever'); tfo = W('v4', 'found')
    body = f"""
    <div class="bg inkbg"></div>
    <div id="e3-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e3-num" style="left:330px;top:120px;opacity:.4">03</div>
      <div class="tag mono" id="e3-tag" style="color:{C['brass']}">EXHIBIT 03 · THE SEARCH</div>
      <div class="head" id="e3-head" style="top:345px;font-size:96px;color:{C['cream']}"><span class="w" id="e3-w0">No trace</span><br><span class="w" id="e3-w1">ever</span> <span class="w" id="e3-w2" style="color:{C['red']}">found</span></div>
      <svg width="1080" height="1920">
        <defs><clipPath id="e3-beam"><circle id="e3-lens" cx="160" cy="880" r="150"/></clipPath></defs>
        {dunes('e3-d0', 860, 26, C['ink2'], phase=.3)}
        <g clip-path="url(#e3-beam)">{dunes('e3-d1', 860, 26, '#8A6A40', phase=.3)}</g>
        <circle id="e3-ring" cx="160" cy="880" r="150" fill="none" stroke="{C['brass']}" stroke-width="6"/>
      </svg>
      <div class="stamp light" id="e3-stamp" style="left:420px;top:970px;background:{C['ink']}">NOTHING</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e3-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15 }}, 0.12);
    tl.fromTo('#e3-num', {{ opacity: 0, x: 60 }}, {{ opacity: .4, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.05);
    // a search lens sweeps the dunes and turns up only sand
    tl.fromTo('#e3-lens, #e3-ring', {{ attr: {{ cx: 160 }} }}, {{ attr: {{ cx: 920 }}, duration: 2.6, ease: 'power1.inOut' }}, 0.2);
    tl.fromTo('#e3-lens, #e3-ring', {{ attr: {{ cy: 880 }} }}, {{ keyframes: [{{ attr: {{ cy: 960 }}, duration: 1.3, ease: 'sine.inOut' }}, {{ attr: {{ cy: 900 }}, duration: 1.3, ease: 'sine.inOut' }}] }}, 0.2);
    wordsIn('#e3-w0', {L(sid, tno) - .05:.3f}); wordsIn('#e3-w1', {L(sid, tev) - .05:.3f}); wordsIn('#e3-w2', {L(sid, tfo) - .05:.3f});
    slam('#e3-stamp', {L(sid, stamps()[2]):.3f}, 6); shake('#e3-cam', {L(sid, stamps()[2]):.3f}, 10);
"""
    return scene(sid, body, script)

if __name__ == '__main__':
    write(HERE, dict(hook=build_hook, ex1=build_ex1, ex2=build_ex2, ex3=build_ex3))
