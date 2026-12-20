"""Animal scale sheet for modellers (doc 17): every species drawn to scale from DT_SpeciesBehaviour, next to a
1.8 m person and the guide vehicle. Plain SVG, no libraries.

    python3 mara/sim/scale_sheet.py      # rewrite docs/mara-reboot/media/animal_scale_sheet.svg

The silhouettes are simple family shapes (a quadruped, a long-necked browser, a crocodile, a standing bird, a perched
bird), stretched to each species' shoulder height and body length. They're for size and proportion checks only; the
look comes from the models (doc 13).
"""
import os

import behaviour_sheets as bs

OUT = os.path.join(bs.ROOT, "docs", "mara-reboot", "media", "animal_scale_sheet.svg")
PX_PER_M = 60
ROWS = [
    ("Megafauna", ["Elephant", "Giraffe", "Hippo", "BlackRhino", "Buffalo", "Eland"]),
    ("Predators", ["Lion", "Leopard", "Cheetah", "SpottedHyena", "AfricanWildDog", "NileCrocodile", "Serval", "Caracal",
                   "BlackBackedJackal", "BatEaredFox", "HoneyBadger"]),
    ("Plains game", ["Wildebeest", "PlainsZebra", "Topi", "Hartebeest", "Waterbuck", "Impala", "GrantsGazelle",
                     "ThomsonsGazelle", "Warthog", "Klipspringer", "KirksDikDik"]),
    ("Primates and birds", ["OliveBaboon", "VervetMonkey", "Secretarybird", "KoriBustard", "GreyCrownedCrane",
                            "GroundHornbill", "MartialEagle", "LilacBreastedRoller"]),
]
INK = "#3b3228"


def shape(family, x, ground, h, length):
    """SVG for one silhouette, standing on `ground`, left edge at x. Sizes in px."""
    if family == "crocodile":
        return ('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f"/>' % (x + length / 2, ground - h * 0.5, length / 2,
                                                                         h * 0.5))
    if family in ("ground_bird", "flier"):
        body_w = min(length, h * 0.7) if family == "ground_bird" else length
        body_h = h * (0.32 if family == "ground_bird" else 0.55)
        legs = h - body_h - h * 0.18 if family == "ground_bird" else h * 0.1
        cx = x + body_w / 2
        top = ground - legs - body_h
        parts = ['<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f"/>' % (cx, top + body_h / 2, body_w / 2, body_h / 2)]
        for dx in (-body_w * 0.12, body_w * 0.12):
            parts.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>' % (cx + dx - 1, ground - legs, 2,
                                                                                   legs))
        if family == "ground_bird":
            nx = cx + body_w * 0.3
            parts.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>' % (nx, top - h * 0.18, max(2, h * 0.05),
                                                                                   h * 0.2))
            parts.append('<circle cx="%.1f" cy="%.1f" r="%.1f"/>' % (nx + 2, top - h * 0.18, max(2.5, h * 0.06)))
        else:
            parts.append('<circle cx="%.1f" cy="%.1f" r="%.1f"/>' % (cx + body_w * 0.3, top, max(2.5, body_h * 0.3)))
        return "".join(parts)
    # quadrupeds: the shoulder top is at h; head-body length includes the head (and the neck for the giraffe,
    # the trunk for the elephant), so the torso is a fraction of it
    torso = length * {"giraffe": 0.5, "elephant": 0.62}.get(family, 0.8)
    body_h = h * {"giraffe": 0.32, "elephant": 0.5, "hippo": 0.62, "warthog": 0.5}.get(family, 0.45)
    body_top = ground - h
    leg_h = h - body_h * 0.7
    parts = ['<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f"/>' % (x, body_top, torso, body_h,
                                                                               body_h / 2)]
    leg_w = max(2.0, torso * (0.13 if family in ("elephant", "hippo") else 0.06))
    for lx in (x + torso * 0.06, x + torso * 0.2, x + torso * 0.72, x + torso * 0.86):
        parts.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>' % (lx, ground - leg_h, leg_w, leg_h))
    if family == "giraffe":
        top = ground - h * 1.6  # head height ~1.6x shoulder height
        hx = x + torso + h * 0.35
        parts.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f %.1f,%.1f"/>' % (
            x + torso * 0.75, body_top + 2, hx - 7, top + 2, hx + 7, top + 10, x + torso, body_top + body_h * 0.65))
        parts.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f"/>' % (hx + 10, top + 6, h * 0.1, h * 0.04))
    else:
        hr = body_h * (0.5 if family == "elephant" else 0.36)
        hx = x + torso + hr * (0.25 if family == "elephant" else 0.55)
        parts.append('<circle cx="%.1f" cy="%.1f" r="%.1f"/>' % (hx, body_top + hr * 0.7, hr))
        if family == "elephant":
            parts.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>' % (
                hx + hr * 0.45, body_top + hr, hr * 0.32, h - hr * 1.3))
    return "".join(parts)


def render():
    behaviour, _, fauna, _ = bs.load()
    b = {r["Name"]: r for r in behaviour}
    gap, label_h, margin = 26, 34, 30
    rows_svg, y = [], margin + 30
    width = 0
    for title, names in ROWS:
        tallest = max(float(b[n]["ShoulderHeight_m"]) * (1.7 if n == "Giraffe" else 1.0) for n in names + ["_p"]
                      if n in b)
        tallest = max(tallest, 2.4)  # the vehicle
        row_h = tallest * PX_PER_M + label_h + 30
        ground = y + 20 + tallest * PX_PER_M
        out = ['<text x="%d" y="%.1f" class="row">%s</text>' % (margin, y + 8, title)]
        x = margin
        # scale references: a 1.8 m person and the guide vehicle (2.4 m to the roof, 4.9 m long)
        px = 1.8 * PX_PER_M
        out.append('<g fill="#8a7f72"><circle cx="%.1f" cy="%.1f" r="%.1f"/><rect x="%.1f" y="%.1f" width="%.1f" '
                   'height="%.1f" rx="4"/></g>' % (x + 12, ground - px + 10, 10, x + 4, ground - px + 22, 16, px - 22))
        out.append('<text x="%.1f" y="%.1f" class="lab">person 1.8 m</text>' % (x, ground + 16))
        x += 70
        if title == "Megafauna":
            vw, vh = 4.9 * PX_PER_M, 2.4 * PX_PER_M
            wr = 0.42 * PX_PER_M
            out.append('<g fill="#9aa08a"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="6"/>'
                       '<rect x="%.1f" y="%.1f" width="%.1f" height="5"/>'
                       '<rect x="%.1f" y="%.1f" width="4" height="%.1f"/><rect x="%.1f" y="%.1f" width="4" height="%.1f"/>'
                       '</g><g fill="#55594a"><circle cx="%.1f" cy="%.1f" r="%.1f"/><circle cx="%.1f" cy="%.1f" r="%.1f"/>'
                       '</g>' % (x, ground - 1.6 * PX_PER_M, vw, 1.2 * PX_PER_M - wr, x + 20, ground - vh, vw - 40,
                                 x + 24, ground - vh, vh - 1.6 * PX_PER_M, x + vw - 28, ground - vh,
                                 vh - 1.6 * PX_PER_M, x + 0.9 * PX_PER_M, ground - wr, wr,
                                 x + vw - 0.9 * PX_PER_M, ground - wr, wr))
            out.append('<text x="%.1f" y="%.1f" class="lab">guide vehicle</text>' % (x, ground + 16))
            x += vw + gap
        for n in names:
            r = b[n]
            h = float(r["ShoulderHeight_m"]) * PX_PER_M
            length = float(r["BodyLength_m"]) * PX_PER_M
            out.append('<g fill="%s">%s</g>' % (INK, shape(r["Family"], x, ground, h, length)))
            label = fauna[n]["CommonName"]
            for long_name, short in (("Western white-bearded w", "W"), ("Common h", "H"), ("Common e", "E"),
                                     ("Common w", "W"), ("African bush e", "E"), ("Eastern black", "Black"),
                                     ("Southern ground", "Ground")):
                label = label.replace(long_name, short)
            out.append('<text x="%.1f" y="%.1f" class="lab">%s</text>' % (x, ground + 16, label))
            out.append('<text x="%.1f" y="%.1f" class="num">%s m</text>' % (x, ground + 29, r["ShoulderHeight_m"]))
            x += max(length + 0.1 * PX_PER_M, 96) + gap
        out.append('<line x1="%d" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#b9ad9c" stroke-width="1"/>' % (
            margin, ground, x, ground))
        width = max(width, x + margin)
        rows_svg.append("\n".join(out))
        y += row_h + 20
    height = y + 10
    head = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">\n'
            '<style>text{font-family:Helvetica,Arial,sans-serif;fill:#3b3228}.row{font-size:18px;font-weight:bold}'
            '.lab{font-size:11px}.num{font-size:10px;fill:#7a6e60}.title{font-size:22px;font-weight:bold}</style>\n'
            '<rect width="100%%" height="100%%" fill="#f4efe6"/>\n'
            '<text x="30" y="34" class="title">MARA: animals to scale (shoulder height; birds standing height)</text>\n'
            % (width, height, width, height))
    note = ('<text x="30" y="%d" class="lab">From mara/data/DT_SpeciesBehaviour.csv by mara/sim/scale_sheet.py. '
            'Simple family shapes for size checks only. 1 m = %d px.</text>\n' % (height - 8, PX_PER_M))
    return head + "\n".join(rows_svg) + "\n" + note + "</svg>\n"


if __name__ == "__main__":
    with open(OUT, "w") as f:
        f.write(render())
    print("wrote", os.path.relpath(OUT, bs.ROOT))
