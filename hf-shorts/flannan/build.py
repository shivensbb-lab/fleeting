"""Flannan Isles lighthouse (1900) cold case as a HyperFrames short: case-specific scenes on the shared engine.
usage: python3 build.py   (writes index.html and compositions/*.html)
Facts: Superintendent Robert Muirhead's report (Northern Lighthouse Board, 8 Jan 1901): relief vessel Hesperus arrived 26 Dec 1900;
slate entries ran to the morning of 15 Dec; two sets of oilskins gone, McArthur's left; storm damage at the west landing,
a box 110 ft above sea level displaced. No bodies were found.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
from hfcase import *

init(os.path.join(HERE, '..', '..', 'cold-cases', 'flannan'),
     dict(ink='#14263A', ink2='#24425E', paper='#ECEAE0', cream='#F8F6EE', brass='#E9B949', blue='#3D7FB0', red='#D9483B'),
     'CASE No.1900-FI', 'What took them?',
     [('A', 'A giant wave', 'SWEPT OFF THE WEST LANDING'),
      ('B', 'One fell in', 'THE OTHERS TRIED TO HELP'),
      ('C', 'Something else', 'NO BODIES WERE EVER FOUND')],
     iris_at=(680, 860), question_hi=['them?'], cap_size=42)

SEA = '#2F6A93'

def keeper(kid, x, y, s=1.0, col=None):
    col = col or C['ink']
    return (f'<g id="{kid}"><circle cx="{x}" cy="{y - 46 * s:.1f}" r="{9 * s:.1f}" fill="{col}"/>'
            f'<rect x="{x - 9 * s:.1f}" y="{y - 36 * s:.1f}" width="{18 * s:.1f}" height="{36 * s:.1f}" rx="{6 * s:.1f}" fill="{col}"/></g>')

def waves(wid, y, amp, col, n=10, w=2200):
    pts = [f'M0,1920 L0,{y}']
    for i in range(n * 2 + 1):
        x = w * i / (n * 2); pts.append(f'Q{x - w / (n * 4):.1f},{y + (amp if i % 2 else -amp)} {x:.1f},{y}')
    pts.append(f'L{w},1920 Z')
    return f'<path id="{wid}" d="{" ".join(pts)}" fill="{col}"/>'

# ---------------------------------------------------------------- hook: the light still turns, the keepers are gone
def build_hook():
    sid = 'hook'; D = S[sid][1]
    lx, ly = 540, 668
    tv = W('v1', 'vanished'); t_out = D - 0.36
    tower = f'M495,{ly + 40} L585,{ly + 40} L612,1010 L468,1010 Z'
    body = f"""
    <div class="bg" style="background:{C['paper']}"></div>
    <div id="hk-cam" style="position:absolute;inset:0">
      <svg width="1080" height="1920">
        <polygon id="hk-beam" points="{lx},{ly} {lx + 900},{ly - 110} {lx + 900},{ly + 110}" fill="{C['brass']}" opacity=".28"/>
        <path d="M300,1060 L380,990 L470,1000 L620,995 L700,980 L800,1060 Z" fill="{C['ink2']}"/>
        <path d="{tower}" fill="{C['cream']}" stroke="{C['ink']}" stroke-width="6"/>
        <rect x="492" y="{ly + 30}" width="96" height="14" fill="{C['ink']}"/>
        <rect x="505" y="{ly - 28}" width="70" height="58" fill="{C['ink2']}"/>
        <path d="M500,{ly - 28} L540,{ly - 62} L580,{ly - 28} Z" fill="{C['red']}"/>
        <circle id="hk-lamp" cx="{lx}" cy="{ly}" r="17" fill="{C['brass']}"/>
        {keeper('hk-k0', 640, 996)}{keeper('hk-k1', 676, 990)}{keeper('hk-k2', 712, 984)}
        <g id="hk-sea">{waves('hk-w0', 1045, 12, SEA)}</g>
        <circle id="hk-door" cx="{lx}" cy="{ly}" r="0" fill="{C['cream']}"/>
      </svg>
      <div class="tag mono" id="hk-tag">{K['case_no']} · <span style="color:{C['red']}">UNSOLVED</span></div>
      <div class="head" id="hk-title" style="top:340px;font-size:96px">{words_html('Three keepers vanished', prefix='hk-w', hi={'vanished': C['red']})}</div>
      <div class="stamp" id="hk-stamp" style="left:120px;top:870px;font-size:54px">1900</div>
    </div>"""
    script = JS + f"""
    // the lamp keeps turning all through the case
    tl.fromTo('#hk-beam', {{ rotation: -30, svgOrigin: '{lx} {ly}' }}, {{ rotation: 160, svgOrigin: '{lx} {ly}', duration: D, ease: 'none' }}, 0);
    tl.fromTo('#hk-sea', {{ x: 0 }}, {{ x: -220, duration: D, ease: 'none' }}, 0);
    slam('#hk-stamp', 0.9, -8); shake('#hk-cam', 0.9, 12);
    // on "vanished" the three figures are gone, one after another
    tl.to('#hk-k0, #hk-k1, #hk-k2', {{ opacity: 0, filter: 'blur(6px)', y: -14, duration: 0.22, ease: 'power3.in', stagger: 0.14 }}, {tv - 0.05:.3f});
    // zoom through the lamp: its light becomes exhibit 1's ground
    tl.to('#hk-tag, #hk-title, #hk-stamp', {{ opacity: 0, filter: 'blur(10px)', duration: 0.18, ease: 'power3.in' }}, {t_out - 0.05:.3f});
    tl.to('#hk-door', {{ attr: {{ r: 1700 }}, duration: 0.34, ease: 'power3.in' }}, {t_out:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 1: the last entry, 15 December
def build_ex1():
    sid = 'ex1'; D = S[sid][1] - S[sid][0]
    tl_ = W('v2', 'last'); t15 = W('v2', '15th'); tdec = W('v2', 'december')
    tiles = []; x0, y0, sz, g = 155, 640, 100, 10
    for i, day in enumerate(range(13, 27)):
        x = x0 + (i % 7) * (sz + g); y = y0 + (i // 7) * (sz + g)
        cls = 'past' if day <= 15 else 'after'
        fill = C['cream'] if day != 26 else C['blue']
        txt = C['ink'] if day != 26 else C['cream']
        tiles.append(f'<g class="e1-t {cls}" id="e1-t{day}"><rect x="{x}" y="{y}" width="{sz}" height="{sz}" rx="14" fill="{fill}" stroke="{C["ink"]}" stroke-width="5"/>'
                     f'<text x="{x + sz / 2}" y="{y + 64}" text-anchor="middle" font-family="Archivo Black" font-size="42" fill="{txt}">{day}</text></g>')
    c15 = (x0 + 2 * (sz + g) + sz / 2, y0 + sz / 2)
    body = f"""
    <div class="bg" style="background:{C['cream']}"></div>
    <div id="e1-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e1-num" style="left:330px;top:120px">01</div>
      <div class="tag mono" id="e1-tag">EXHIBIT 01 · THE SLATE · DEC 1900</div>
      <div class="head" id="e1-head" style="top:350px;font-size:96px"><span class="w" id="e1-w0">Last entry:</span><br><span class="w" id="e1-w1" style="color:{C['red']}">15 December</span></div>
      <svg width="1080" height="1920">
        {''.join(tiles)}
        <circle id="e1-ring" cx="{c15[0]}" cy="{c15[1]}" r="66" fill="none" stroke="{C['red']}" stroke-width="9" pathLength="1" stroke-dasharray="0 1"/>
        <text id="e1-boat" x="{x0 + 5 * (sz + g) + sz / 2}" y="{y0 + 2 * (sz + g) + 34}" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="28" fill="{C['blue']}">RELIEF BOAT ↑</text>
      </svg>
      <div class="stamp" id="e1-stamp" style="left:420px;top:960px;font-size:56px">THEN NOTHING</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e1-num', {{ opacity: 0, x: 60 }}, {{ opacity: .55, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.02);
    tl.fromTo('#e1-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15 }}, 0.05);
    tl.fromTo('.e1-t', {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: 'expo.out', stagger: 0.035 }}, 0.1);
    wordsIn('#e1-w0', {L(sid, tl_) - .05:.3f}); wordsIn('#e1-w1', {L(sid, t15) - .05:.3f});
    tl.to('#e1-ring', {{ strokeDasharray: '1 0', duration: 0.45, ease: 'power2.inOut' }}, {L(sid, t15):.3f});
    // every day after the 15th goes blank, until the boat on the 26th
    tl.to('.e1-t.after:not(#e1-t26)', {{ opacity: 0.22, duration: 0.2, ease: 'power2.out', stagger: 0.05 }}, {L(sid, stamps()[1]) - 0.35:.3f});
    slam('#e1-stamp', {L(sid, stamps()[1]):.3f}, -6); shake('#e1-cam', {L(sid, stamps()[1]):.3f}, 10);
    tl.fromTo('#e1-boat', {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: 'expo.out' }}, {L(sid, tdec) + 0.2:.3f});
    tl.to('#e1-cam', {{ x: -1250, duration: 0.3, ease: 'power3.in' }}, D - 0.3);
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 2: two oilskins gone, one left
def coat(cid, x, y, col):
    return (f'<g id="{cid}"><path d="M{x - 40},{y + 30} Q{x},{y - 20} {x + 40},{y + 30} L{x + 70},{y + 60} L{x + 95},{y + 230} L{x + 62},{y + 236} L{x + 58},{y + 120} '
            f'L{x + 66},{y + 300} L{x - 66},{y + 300} L{x - 58},{y + 120} L{x - 62},{y + 236} L{x - 95},{y + 230} L{x - 70},{y + 60} Z" fill="{col}" stroke="{C["ink"]}" stroke-width="6" stroke-linejoin="round"/>'
            f'<line x1="{x}" y1="{y + 60}" x2="{x}" y2="{y + 296}" stroke="{C["ink"]}" stroke-width="4"/>'
            + ''.join(f'<circle cx="{x + 14}" cy="{y + 100 + k * 55}" r="6" fill="{C["ink"]}"/>' for k in range(4)) + '</g>')

def build_ex2():
    sid = 'ex2'; D = S[sid][1] - S[sid][0]
    tgo = W('v3', 'gone'); tth = W('v3', 'third'); tst = W('v3', 'still')
    xs = [290, 540, 790]; y = 660
    body = f"""
    <div class="bg paper" id="e2-bg"></div>
    <div class="bg" id="e2-flood" style="background:{C['ink']};opacity:0"></div>
    <div id="e2-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e2-num" style="left:330px;top:120px">02</div>
      <div class="tag mono" id="e2-tag">EXHIBIT 02 · THE PEGS</div>
      <div class="head" id="e2-head" style="top:350px;font-size:96px"><span class="w" id="e2-w0">Two gone.</span><br><span class="w" id="e2-w1" style="color:{C['red']}">One left.</span></div>
      <svg width="1080" height="1920">
        <rect x="140" y="{y - 40}" width="800" height="26" rx="8" fill="#8A6A48"/>
        {''.join(f'<circle cx="{x}" cy="{y - 27}" r="10" fill="{C["ink"]}"/>' for x in xs)}
        <g id="e2-c0">{coat('e2-c0i', xs[0], y, C['brass'])}</g>
        <g id="e2-c1">{coat('e2-c1i', xs[1], y, C['brass'])}</g>
        <g id="e2-c2">{coat('e2-c2i', xs[2], y, C['brass'])}</g>
      </svg>
      <div class="stamp" id="e2-stamp" style="left:560px;top:1000px;font-size:50px">McARTHUR'S</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e2-cam', {{ x: 1250 }}, {{ x: 0, duration: 0.42, ease: 'expo.out' }}, 0);
    tl.fromTo('#e2-tag', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, 0.15);
    // the coats sway on their pegs; two are lifted away on "gone"
    tl.fromTo('#e2-c0, #e2-c1, #e2-c2', {{ rotation: -2.5, transformOrigin: '50% 0%' }}, {{ rotation: 2.5, transformOrigin: '50% 0%', duration: 1.4, ease: 'sine.inOut', stagger: 0.2 }}, 0.1);
    tl.to('#e2-c0, #e2-c1', {{ y: -700, opacity: 0, duration: 0.42, ease: 'power3.in', stagger: 0.12 }}, {L(sid, tgo) - 0.2:.3f});
    wordsIn('#e2-w0', {L(sid, tgo) - .05:.3f}); wordsIn('#e2-w1', {L(sid, tth) - .05:.3f});
    tl.to('#e2-c2', {{ scale: 1.12, transformOrigin: '50% 0%', duration: 0.6, ease: 'power2.inOut' }}, {L(sid, tth):.3f});
    slam('#e2-stamp', {L(sid, stamps()[2]):.3f}, -5); shake('#e2-cam', {L(sid, stamps()[2]):.3f}, 10);
    // colour flood to night while the last coat holds; exhibit 3 opens on ink
    tl.to('#e2-flood', {{ opacity: 1, duration: 0.4, ease: 'power2.inOut' }}, {D - 0.42:.3f});
    tl.to('#e2-head .w, #e2-tag, #e2-num, #e2-stamp', {{ opacity: 0, duration: 0.25, ease: 'power3.in' }}, {D - 0.42:.3f});
    tl.to('#e2-c2', {{ opacity: 0, filter: 'blur(8px)', duration: 0.16, ease: 'power3.in' }}, {D - 0.17:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 3: storm damage 110 ft up
def build_ex3():
    sid = 'ex3'
    sy, ly = 1060, 640                      # sea level, ledge (~110 ft): 420 px = 110 ft
    ft = lambda f: sy - f * (sy - ly) / 110
    tst = W('v4', 'storm'); thu = W('v4', 'hundred'); tab = W('v4', 'above')
    wave = 'M100,1060 C160,900 240,700 380,640 C470,600 560,620 600,660 C540,650 500,700 520,760 C560,860 600,960 640,1060 Z'
    body = f"""
    <div class="bg inkbg"></div>
    <div id="e3-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e3-num" style="left:330px;top:120px;opacity:.4">03</div>
      <div class="tag mono" id="e3-tag" style="color:{C['brass']}">EXHIBIT 03 · WEST LANDING</div>
      <div class="head" id="e3-head" style="top:345px;font-size:92px;color:{C['cream']}"><span class="w" id="e3-w0">Smashed</span><br><span class="w" id="e3-w1" style="color:{C['red']}">100+ ft</span> <span class="w" id="e3-w2">up</span></div>
      <svg width="1080" height="1920">
        <path d="M620,{ly} L980,{ly - 30} L980,1100 L560,1100 L600,900 Z" fill="{C['ink2']}"/>
        <rect x="610" y="{ly - 8}" width="370" height="10" fill="{C['cream']}" opacity=".5"/>
        <g id="e3-box"><rect x="690" y="{ly - 58}" width="70" height="50" rx="6" fill="{C['brass']}" stroke="{C['cream']}" stroke-width="4"/></g>
        <line x1="150" y1="{sy}" x2="150" y2="{ly}" stroke="{C['cream']}" stroke-width="4"/>
        {''.join(f'<line x1="140" y1="{ft(f):.0f}" x2="175" y2="{ft(f):.0f}" stroke="{C["cream"]}" stroke-width="4"/><text x="186" y="{ft(f) + 10:.0f}" font-family="JetBrains Mono" font-weight="700" font-size="28" fill="{C["cream"]}">{f} FT</text>' for f in (0, 50, 110))}
        <g id="e3-wave"><path d="{wave}" fill="{SEA}" opacity=".95"/></g>
        <g id="e3-sea">{waves('e3-w0', sy, 14, SEA)}</g>
      </svg>
      <div class="stamp light" id="e3-stamp" style="left:480px;top:820px;font-size:50px;background:{C['ink']}">110 FT UP</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e3-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15 }}, 0.12);
    tl.fromTo('#e3-num', {{ opacity: 0, x: 60 }}, {{ opacity: .4, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.05);
    tl.fromTo('#e3-sea', {{ x: 0 }}, {{ x: -300, duration: 5, ease: 'none' }}, 0);
    // the storm sea climbs the cliff to the ledge, knocks the box, and falls back
    tl.fromTo('#e3-wave', {{ scaleY: 0.08, svgOrigin: '370 {sy}' }}, {{ keyframes: [{{ scaleY: 1.05, duration: 0.75, ease: 'power2.out' }}, {{ scaleY: 0.08, duration: 0.9, ease: 'power2.in' }}], svgOrigin: '370 {sy}' }}, {L(sid, tst) - 0.3:.3f});
    tl.to('#e3-box', {{ x: 120, rotation: 24, svgOrigin: '725 {ly - 8}', duration: 0.4, ease: 'power3.out' }}, {L(sid, tst) + 0.4:.3f});
    wordsIn('#e3-w0', {L(sid, W('v4', 'smashed')) - .05:.3f}); wordsIn('#e3-w1', {L(sid, thu) - .1:.3f}); wordsIn('#e3-w2', {L(sid, tab) - .05:.3f});
    slam('#e3-stamp', {L(sid, stamps()[3]):.3f}, 6); shake('#e3-cam', {L(sid, stamps()[3]):.3f}, 10);
"""
    return scene(sid, body, script)

if __name__ == '__main__':
    write(HERE, dict(hook=build_hook, ex1=build_ex1, ex2=build_ex2, ex3=build_ex3))
