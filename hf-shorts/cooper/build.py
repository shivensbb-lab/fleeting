"""D. B. Cooper (1971) cold case as a HyperFrames short: case-specific scenes on the shared engine.
usage: python3 build.py   (writes index.html and compositions/*.html)
Facts (FBI case file, NORJAK): 24 Nov 1971, Northwest Orient 305 (Boeing 727); $200,000 in $20 bills and four parachutes delivered at
Seattle-Tacoma; he jumped from the aft airstair at night in rain over SW Washington, ~10,000 ft; Feb 1980, 8-year-old Brian Ingram found
$5,800 of the ransom at Tena Bar on the Columbia River; the FBI suspended the active investigation in July 2016.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
from hfcase import *

init(os.path.join(HERE, '..', '..', 'cold-cases', 'cooper'),
     dict(ink='#1A1E2E', ink2='#2E3550', paper='#EEE9DD', cream='#FAF6EC', brass='#E0A63A', blue='#4A78B8', red='#D7443A'),
     'CASE No.1971-DBC', 'Where is he?',
     [('A', 'Died in the jump', 'RAIN, DARK, DEEP FOREST'),
      ('B', 'Got away', 'MOST OF THE CASH NEVER TURNED UP'),
      ('C', 'Hiding in plain sight', 'FBI SHELVED THE CASE IN 2016')],
     iris_at=(720, 740), question_hi=['he?'], cap_size=42)

CASH = '#5E8C5A'; CLOUD = '#C9CED8'

def plane(pid, s=1.0, col=None):
    """Boeing 727-ish side view, nose at x=0, flying left; aft airstair hinge at (440, 735)"""
    col = col or C['ink']
    return (f'<g id="{pid}"><ellipse cx="40" cy="712" rx="44" ry="22" fill="{col}"/>'
            f'<rect x="30" y="690" width="420" height="45" rx="20" fill="{col}"/>'
            f'<path d="M160,720 L330,720 L250,790 L215,790 Z" fill="{C["ink2"]}"/>'
            f'<path d="M380,692 L430,600 L470,600 L460,692 Z" fill="{col}"/><rect x="395" y="590" width="110" height="14" rx="6" fill="{col}"/>'
            + ''.join(f'<circle cx="{80 + k * 34}" cy="706" r="5" fill="{C["cream"]}"/>' for k in range(9)) + '</g>')

def person(x, y, s=1.0, col=None):
    col = col or C['ink']
    return (f'<circle cx="{x}" cy="{y - 30 * s:.1f}" r="{8 * s:.1f}" fill="{col}"/>'
            f'<rect x="{x - 7 * s:.1f}" y="{y - 22 * s:.1f}" width="{14 * s:.1f}" height="{26 * s:.1f}" rx="{4 * s:.1f}" fill="{col}"/>')

def cloud(cid, x, y, s, col):
    return f'<g id="{cid}">' + ''.join(f'<circle cx="{x + dx * s:.1f}" cy="{y + dy * s:.1f}" r="{r * s:.1f}" fill="{col}"/>' for dx, dy, r in ((0, 0, 60), (70, -25, 70), (150, 0, 58), (75, 20, 60))) + '</g>'

def pines(y, col, n=14, x0=120, w=840, h=90):
    return ''.join(f'<polygon points="{x0 + (i + .5) * w / n:.1f},{y - h * (.8 + .4 * ((i * 37) % 7) / 7):.1f} {x0 + i * w / n - 6:.1f},{y} {x0 + (i + 1) * w / n + 6:.1f},{y}" fill="{col}"/>' for i in range(n))

# ---------------------------------------------------------------- hook: a jet, a jump, a parachute, gone
def build_hook():
    sid = 'hook'; D = S[sid][1]
    ox0, dox = 760, -1500
    tj = 1.35; oxj = ox0 + dox * tj / D; jx, jy = oxj + 470, 780
    tnv = W('v1', 'never'); t_out = D - 0.36
    body = f"""
    <div class="bg" style="background:{C['paper']}"></div>
    <div id="hk-cam" style="position:absolute;inset:0">
      <svg width="1080" height="1920">
        <rect x="0" y="960" width="1080" height="960" fill="{C['ink2']}"/>
        {pines(985, C['ink'], n=18, x0=0, w=1080, h=110)}
        <g id="hk-cl">{cloud('hk-c0', 80, 900, 1.2, CLOUD)}{cloud('hk-c1', 520, 930, 1.4, CLOUD)}{cloud('hk-c2', 900, 890, 1.1, CLOUD)}</g>
        <g id="hk-pl">{plane('hk-p')}</g>
        <g id="hk-j"><path id="hk-chute" d="M{jx - 46:.1f},{jy - 40} Q{jx:.1f},{jy - 120} {jx + 46:.1f},{jy - 40} Z" fill="{C['red']}"/>
          <line x1="{jx - 44:.1f}" y1="{jy - 40}" x2="{jx:.1f}" y2="{jy - 10}" stroke="{C['ink']}" stroke-width="2"/><line x1="{jx + 44:.1f}" y1="{jy - 40}" x2="{jx:.1f}" y2="{jy - 10}" stroke="{C['ink']}" stroke-width="2"/>
          {person(jx, jy + 20, 1.0)}</g>
        <circle id="hk-door" cx="560" cy="930" r="0" fill="{C['cream']}"/>
      </svg>
      <div class="tag mono" id="hk-tag">{K['case_no']} · <span style="color:{C['red']}">UNSOLVED</span></div>
      <div class="head" id="hk-title" style="top:340px;font-size:86px">{words_html('Jumped with', prefix='hk-w')}<br><span class="w" id="hk-money" style="color:{C['red']}">$200,000</span></div>
      <div class="head" id="hk-nf" style="top:545px;font-size:64px;color:{C['ink2']}">Never found.</div>
      <div class="stamp" id="hk-stamp" style="left:580px;top:600px;font-size:54px">1971</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#hk-pl', {{ x: {ox0} }}, {{ x: {ox0 + dox}, duration: D, ease: 'none' }}, 0);
    tl.fromTo('#hk-cl', {{ x: 0 }}, {{ x: 70, duration: D, ease: 'none' }}, 0);
    slam('#hk-stamp', 0.9, -8); shake('#hk-cam', 0.9, 12);
    // out of the back of the jet: fall, the canopy snaps open, he drifts down into the cloud and is gone
    tl.fromTo('#hk-j', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.05 }}, {tj:.3f});
    tl.fromTo('#hk-j', {{ x: 0, y: 0 }}, {{ x: 60, y: 160, duration: {tnv - tj + 0.2:.2f}, ease: 'power1.in' }}, {tj:.3f});
    tl.fromTo('#hk-chute', {{ scale: 0, svgOrigin: '{jx:.1f} {jy - 10}' }}, {{ scale: 1, svgOrigin: '{jx:.1f} {jy - 10}', duration: 0.45, ease: 'back.out(2)' }}, {tj + 0.4:.3f});
    tl.to('#hk-j', {{ opacity: 0, filter: 'blur(6px)', duration: 0.3, ease: 'power2.in' }}, {tnv - 0.1:.3f});
    tl.fromTo('#hk-nf', {{ opacity: 0, filter: 'blur(8px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.2, ease: 'power4.out' }}, {tnv - 0.05:.3f});
    // zoom through the cloud: it fills the frame and becomes exhibit 1's ground
    tl.to('#hk-tag, #hk-title, #hk-nf, #hk-stamp', {{ opacity: 0, filter: 'blur(10px)', duration: 0.18, ease: 'power3.in' }}, {t_out - 0.05:.3f});
    tl.to('#hk-door', {{ attr: {{ r: 1700 }}, duration: 0.34, ease: 'power3.in' }}, {t_out:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 1: four parachutes and the money
def build_ex1():
    sid = 'ex1'; D = S[sid][1] - S[sid][0]
    t71 = W('v2', '1971'); t4 = W('v2', 'four'); tmo = W('v2', 'money')
    bricks = ''.join(f'<g class="e1-b"><rect x="160" y="{1000 - (k + 1) * 32}" width="300" height="28" rx="5" fill="{CASH}" stroke="{C["ink"]}" stroke-width="4"/>'
                     f'<rect x="290" y="{1000 - (k + 1) * 32}" width="40" height="28" fill="{C["cream"]}" opacity=".85"/></g>' for k in range(10))
    packs = ''.join(f'<g class="e1-p"><rect x="{560 + (k % 2) * 175}" y="{690 + (k // 2) * 170}" width="150" height="150" rx="22" fill="#7C7A52" stroke="{C["ink"]}" stroke-width="5"/>'
                    f'<line x1="{600 + (k % 2) * 175}" y1="{690 + (k // 2) * 170}" x2="{600 + (k % 2) * 175}" y2="{840 + (k // 2) * 170}" stroke="{C["ink"]}" stroke-width="6"/>'
                    f'<line x1="{670 + (k % 2) * 175}" y1="{690 + (k // 2) * 170}" x2="{670 + (k % 2) * 175}" y2="{840 + (k // 2) * 170}" stroke="{C["ink"]}" stroke-width="6"/></g>' for k in range(4))
    body = f"""
    <div class="bg" style="background:{C['cream']}"></div>
    <div id="e1-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e1-num" style="left:330px;top:120px">01</div>
      <div class="tag mono" id="e1-tag">EXHIBIT 01 · SEATTLE-TACOMA</div>
      <div class="head" id="e1-head" style="top:345px;font-size:84px"><span class="w" id="e1-w0" style="color:{C['red']}">1971:</span> <span class="w" id="e1-w1">4 parachutes</span><br><span class="w" id="e1-w2">+ the money</span></div>
      <svg width="1080" height="1920">{bricks}{packs}</svg>
      <div class="mono" id="e1-count" style="position:absolute;left:160px;top:1010px;width:300px;text-align:center;font-size:38px;color:{C['ink']}">$<span id="e1-n">0</span></div>
      <div class="stamp" id="e1-stamp" style="left:170px;top:760px;font-size:62px">PAID</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e1-num', {{ opacity: 0, x: 60 }}, {{ opacity: .55, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.02);
    tl.fromTo('#e1-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15 }}, 0.05);
    wordsIn('#e1-w0', {L(sid, t71) - .05:.3f}); wordsIn('#e1-w1', {L(sid, t4) - .05:.3f}); wordsIn('#e1-w2', {L(sid, tmo) - .1:.3f});
    // the ransom stacks up brick by brick while the counter runs to $200,000
    tl.fromTo('.e1-b', {{ y: -260, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.32, ease: 'power3.in', stagger: 0.13 }}, {L(sid, t71) - 0.1:.3f});
    const n = document.querySelector('#e1-n'); const c = {{ v: 0 }};
    tl.fromTo(c, {{ v: 0 }}, {{ v: 200000, duration: 1.55, ease: 'power1.inOut', onUpdate: () => {{ n.textContent = (Math.round(c.v / 1000) * 1000).toLocaleString('en-US'); }} }}, {L(sid, t71):.3f});
    slam('#e1-stamp', {L(sid, stamps()[1]):.3f}, -8); shake('#e1-cam', {L(sid, stamps()[1]):.3f}, 10);
    tl.fromTo('.e1-p', {{ y: -120, opacity: 0, scale: 0.8, transformOrigin: '50% 50%' }}, {{ y: 0, opacity: 1, scale: 1, transformOrigin: '50% 50%', duration: 0.45, ease: 'back.out(1.6)', stagger: 0.11 }}, {L(sid, t4) - 0.05:.3f});
    tl.to('#e1-cam', {{ x: -1250, duration: 0.3, ease: 'power3.in' }}, D - 0.3);
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 2: out the back stairs, into the rain
def build_ex2():
    sid = 'ex2'; D = S[sid][1] - S[sid][0]
    tbk = W('v3', 'back'); tni = W('v3', 'rainy'); tfo = W('v3', 'forest'); tju = W('v3', 'jumped')
    px, py = 120, 600; pw, ph = 840, 480
    rain = ''.join(f'<line x1="{px + (i * 53) % pw:.0f}" y1="{py - 480 + (i * 97) % 960:.0f}" x2="{px + (i * 53) % pw - 10:.0f}" y2="{py - 480 + (i * 97) % 960 + 36:.0f}" stroke="{C["cream"]}" stroke-width="3" opacity=".35"/>' for i in range(70))
    hx, hy = 560, 760                       # airstair hinge
    body = f"""
    <div class="bg paper"></div>
    <div class="bg" id="e2-flood" style="background:{C['ink']};opacity:0"></div>
    <div id="e2-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e2-num" style="left:330px;top:120px">02</div>
      <div class="tag mono" id="e2-tag">EXHIBIT 02 · SW WASHINGTON</div>
      <div class="head" id="e2-head" style="top:345px;font-size:92px"><span class="w" id="e2-w0">Back stairs.</span><br><span class="w" id="e2-w1" style="color:{C['red']}">Rainy night.</span></div>
      <svg width="1080" height="1920">
        <defs><clipPath id="e2-clip"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="26"/></clipPath></defs>
        <g clip-path="url(#e2-clip)">
          <rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="{C['ink']}"/>
          <path d="M{px},{hy - 70} L{hx + 40},{hy - 70} L{hx + 120},{hy - 140} L{hx + 170},{hy - 140} L{hx + 110},{hy - 20} L{px},{hy - 20} Z" fill="{C['ink2']}"/>
          <g id="e2-stair"><rect x="{hx - 10}" y="{hy - 22}" width="130" height="16" rx="4" fill="{C['brass']}"/>
            {''.join(f'<line x1="{hx + 10 + k * 24}" y1="{hy - 22}" x2="{hx + 10 + k * 24}" y2="{hy - 6}" stroke="{C["ink"]}" stroke-width="4"/>' for k in range(5))}</g>
          <g id="e2-man">{person(hx + 20, hy - 24, 1.3, C['cream'])}</g>
          <g id="e2-rain">{rain}</g>
          {pines(py + ph + 4, '#0E1220', n=12, x0=px, w=pw, h=120)}
        </g>
        <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="26" fill="none" stroke="{C['ink']}" stroke-width="8"/>
      </svg>
      <div class="stamp light" id="e2-stamp" style="left:170px;top:640px;font-size:50px;background:{C['ink']}">~10,000 FT</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e2-cam', {{ x: 1250 }}, {{ x: 0, duration: 0.42, ease: 'expo.out' }}, 0);
    tl.fromTo('#e2-tag', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, 0.15);
    tl.fromTo('#e2-rain', {{ y: 0, x: 0 }}, {{ y: 480, x: -100, duration: D, ease: 'none' }}, 0);
    // the airstair swings down, he walks to its end and drops into the dark above the trees
    tl.fromTo('#e2-stair', {{ rotation: 0, svgOrigin: '{hx - 10} {hy - 14}' }}, {{ rotation: 32, svgOrigin: '{hx - 10} {hy - 14}', duration: 0.7, ease: 'power2.inOut' }}, {L(sid, tbk) - 0.3:.3f});
    tl.fromTo('#e2-man', {{ x: 0, y: 0 }}, {{ x: 80, y: 46, duration: 0.6, ease: 'power1.inOut' }}, {L(sid, tbk) + 0.45:.3f});
    tl.to('#e2-man', {{ x: 160, y: 520, rotation: 40, svgOrigin: '{hx + 20} {hy - 40}', duration: 1.1, ease: 'power2.in' }}, {L(sid, tni) - 0.2:.3f});
    wordsIn('#e2-w0', {L(sid, tbk) - .05:.3f}); wordsIn('#e2-w1', {L(sid, tni) - .05:.3f});
    slam('#e2-stamp', {L(sid, stamps()[2]):.3f}, -5); shake('#e2-cam', {L(sid, stamps()[2]):.3f}, 10);
    tl.to('#e2-flood', {{ opacity: 1, duration: 0.4, ease: 'power2.inOut' }}, {D - 0.42:.3f});
    tl.to('#e2-head .w, #e2-tag, #e2-num, #e2-stamp', {{ opacity: 0, duration: 0.25, ease: 'power3.in' }}, {D - 0.42:.3f});
    tl.to('#e2-cam svg', {{ opacity: 0, filter: 'blur(8px)', duration: 0.16, ease: 'power3.in' }}, {D - 0.17:.3f});
"""
    return scene(sid, body, script)

# ---------------------------------------------------------------- exhibit 3: $5,800 on a riverbank
def build_ex3():
    sid = 'ex3'
    t80 = W('v4', '1980'); tki = W('v4', 'kid'); t58 = W('v4', '$5'); tri = W('v4', 'river')
    bundles = ''.join(f'<g class="e3-b"><rect x="{x}" y="{y}" width="150" height="70" rx="8" fill="{CASH}" stroke="{C["cream"]}" stroke-width="4" transform="rotate({r} {x + 75} {y + 35})"/>'
                      f'<rect x="{x + 62}" y="{y}" width="26" height="70" fill="{C["cream"]}" opacity=".8" transform="rotate({r} {x + 75} {y + 35})"/></g>'
                      for x, y, r in ((230, 880, -8), (420, 905, 6), (330, 960, -3)))
    body = f"""
    <div class="bg inkbg"></div>
    <div id="e3-cam" style="position:absolute;inset:0">
      <div class="numeral" data-layout-ignore id="e3-num" style="left:330px;top:120px;opacity:.4">03</div>
      <div class="tag mono" id="e3-tag" style="color:{C['brass']}">EXHIBIT 03 · COLUMBIA RIVER</div>
      <div class="head" id="e3-head" style="top:345px;font-size:92px;color:{C['cream']}"><span class="w" id="e3-w0">1980:</span> <span class="w" id="e3-w1" style="color:{C['red']}">$5,800</span><br><span class="w" id="e3-w2">by a river</span></div>
      <svg width="1080" height="1920">
        <path id="e3-river" d="M0,640 C300,700 700,620 1080,690 L1080,820 C700,760 340,860 0,800 Z" fill="{C['blue']}"/>
        <path d="M0,800 C340,860 700,760 1080,820 L1080,1100 L0,1100 Z" fill="#B99A68"/>
        {bundles}
        <path id="e3-sand" d="M150,1100 L150,960 C260,900 520,920 640,980 L660,1100 Z" fill="#B99A68"/>
        <g id="e3-kid">{person(760, 960, 2.0, C['ink'])}</g>
      </svg>
      <div class="stamp light" id="e3-stamp" style="left:560px;top:690px;background:{C['ink']}">FOUND</div>
    </div>"""
    script = JS + f"""
    tl.fromTo('#e3-tag', {{ opacity: 0, filter: 'blur(6px)' }}, {{ opacity: 1, filter: 'blur(0px)', duration: 0.15 }}, 0.12);
    tl.fromTo('#e3-num', {{ opacity: 0, x: 60 }}, {{ opacity: .4, x: 0, duration: 0.9, ease: 'expo.out' }}, 0.05);
    tl.fromTo('#e3-river', {{ x: 0 }}, {{ x: -40, duration: 5, ease: 'sine.inOut' }}, 0);
    wordsIn('#e3-w0', {L(sid, t80) - .05:.3f}); wordsIn('#e3-w1', {L(sid, t58) - .1:.3f}); wordsIn('#e3-w2', {L(sid, tri) - .05:.3f});
    // a kid digs at the bank: the sand slides away and the bundles come up
    tl.fromTo('#e3-kid', {{ x: 160, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.6, ease: 'expo.out' }}, {L(sid, tki) - 0.4:.3f});
    tl.to('#e3-sand', {{ y: 160, opacity: 0, duration: 0.6, ease: 'power2.in' }}, {L(sid, tki):.3f});
    tl.fromTo('.e3-b', {{ y: 60, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.45, ease: 'expo.out', stagger: 0.12 }}, {L(sid, tki) + 0.25:.3f});
    slam('#e3-stamp', {L(sid, stamps()[3]):.3f}, 6); shake('#e3-cam', {L(sid, stamps()[3]):.3f}, 10);
"""
    return scene(sid, body, script)

if __name__ == '__main__':
    write(HERE, dict(hook=build_hook, ex1=build_ex1, ex2=build_ex2, ex3=build_ex3))
