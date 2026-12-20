"""Published adult ranges for the 36 species, used to check DT_SpeciesBehaviour (test_species_ranges.py, doc 15).

Each row: (shoulder or standing height m, head-and-body length m, mass kg, top speed m/s), each as (low, high),
then the sources. Ranges span both sexes; the game's values are adult (male where the sexes differ), so they must
sit inside. Top speed is the fastest reported sprint (or flight, for birds that don't run); the game's SprintMps
(FlyMps for perching birds) must not be above it, and should be within 35% below it.

Sources (read 2026-12-20; W = the species' English Wikipedia article; where a long article's tail was only
skimmed, a figure may still need a second look):
  W        en.wikipedia.org/wiki/<species>
  WILSON   Wilson et al. 2013, "Locomotion dynamics of hunting in wild cheetahs", Nature 498:185 (top 25.9 m/s
           measured in wild hunts; 29 m/s in Sharp 1997, J. Zool. 241:493, on a track)
  HUTCH    Hutchinson et al. 2003, "Are fast-moving elephants really running?", Nature 422:493 (6.8 m/s)
  FG       part of the row isn't stated in the article (usually the top speed): a common field-guide value, to be
           confirmed in a printed guide (Kingdon, Estes) on Shiv's side
"""

W, WILSON, HUTCH, FG = "W", "WILSON", "HUTCH", "FG"

# name: ((h lo, h hi), (len lo, len hi), (kg lo, kg hi), (top lo, top hi) m/s, sources)
RANGES = {
    "Lion": ((1.0, 1.25), (1.6, 2.08), (118, 225), (13.3, 20.6), (W, FG)),
    "Leopard": ((0.45, 0.8), (0.9, 1.9), (24, 90), (14, 16.5), (W, FG)),
    "Cheetah": ((0.67, 0.94), (1.1, 1.5), (21, 65), (25.8, 29), (W, WILSON)),
    "SpottedHyena": ((0.7, 0.915), (0.95, 1.66), (44, 86), (13.9, 16.7), (W,)),
    "NileCrocodile": ((0.3, 0.6), (3.5, 5.0), (225, 750), (3.9, 3.9), (W, FG)),
    "AfricanWildDog": ((0.6, 0.75), (0.71, 1.12), (18, 36), (18.3, 18.3), (W,)),
    "Elephant": ((2.47, 3.36), (4.5, 7.5), (2600, 6900), (6.8, 6.8), (W, HUTCH, FG)),
    "BlackRhino": ((1.32, 1.8), (2.8, 3.75), (800, 1400), (13.9, 15.3), (W,)),
    "Hippo": ((1.3, 1.65), (3.3, 3.45), (1300, 1500), (8.3, 8.3), (W,)),
    "Giraffe": ((2.5, 3.7), (3.8, 4.7), (828, 1300), (16.7, 17.8), (W, FG)),
    "Buffalo": ((1.4, 1.6), (2.1, 3.0), (500, 900), (15.3, 16.7), (W,)),
    "Wildebeest": ((1.15, 1.45), (1.7, 2.4), (140, 290), (22.2, 22.2), (W,)),
    "PlainsZebra": ((1.27, 1.4), (2.17, 2.46), (175, 322), (16.7, 19.4), (W,)),
    "Topi": ((1.04, 1.26), (1.5, 2.1), (90, 160), (19.4, 19.4), (FG,)),
    "Eland": ((1.25, 1.83), (2.0, 3.45), (300, 942), (11.1, 11.1), (W,)),
    "Hartebeest": ((1.0, 1.5), (2.0, 2.5), (100, 200), (19.4, 22.2), (W, FG)),
    "Waterbuck": ((1.19, 1.27), (1.77, 2.35), (161, 262), (13, 15), (W, FG)),
    "Impala": ((0.7, 0.92), (1.2, 1.6), (40, 76), (16, 25), (W, FG)),
    "ThomsonsGazelle": ((0.6, 0.7), (0.8, 1.2), (15, 35), (19.4, 22.2), (W, FG)),
    "GrantsGazelle": ((0.75, 0.95), (1.4, 1.66), (35, 80), (19.4, 22), (W, FG)),
    "Warthog": ((0.635, 0.85), (0.9, 1.5), (45, 150), (13.3, 13.3), (W,)),
    "KirksDikDik": ((0.35, 0.45), (0.55, 0.72), (3.8, 7.2), (11.7, 11.7), (W, FG)),
    "Klipspringer": ((0.43, 0.6), (0.75, 1.15), (8, 18), (11, 13), (W, FG)),
    "BlackBackedJackal": ((0.38, 0.48), (0.67, 0.81), (6, 13), (15.3, 16.7), (W, FG)),
    "BatEaredFox": ((0.3, 0.4), (0.46, 0.66), (3, 5.3), (13.9, 13.9), (W, FG)),
    "Serval": ((0.54, 0.62), (0.67, 1.0), (8, 18), (13.9, 22), (W, FG)),
    "Caracal": ((0.4, 0.5), (0.71, 1.08), (7, 19), (16, 22), (W, FG)),
    "HoneyBadger": ((0.23, 0.28), (0.55, 0.77), (5, 16), (8.3, 8.3), (W, FG)),
    "OliveBaboon": ((0.55, 0.7), (0.5, 1.14), (10, 37), (12, 12), (W, FG)),
    "VervetMonkey": ((0.25, 0.35), (0.3, 0.6), (3.4, 8), (11, 12), (W, FG)),
    "MartialEagle": ((0.78, 0.96), (0.78, 0.96), (2.2, 6.5), (15, 20), (W, FG)),
    "Secretarybird": ((1.2, 1.37), (1.1, 1.5), (3.74, 4.27), (8, 9), (W, FG)),
    "KoriBustard": ((0.71, 1.5), (0.9, 1.35), (4.8, 18), (6, 7), (W, FG)),
    "GreyCrownedCrane": ((0.9, 1.1), (1.0, 1.12), (3, 4), (6, 7), (W, FG)),
    "GroundHornbill": ((0.9, 1.29), (0.9, 1.29), (2.2, 6.2), (7, 8), (W, FG)),
    "LilacBreastedRoller": ((0.2, 0.3), (0.36, 0.38), (0.087, 0.11), (12, 15), (W, FG)),
}

LABELS = {W: "the species' English Wikipedia article (read 2026-12-20)",
          WILSON: "Wilson et al. 2013, Nature 498:185; Sharp 1997, J. Zool. 241:493",
          HUTCH: "Hutchinson et al. 2003, Nature 422:493",
          FG: "a figure the article doesn't state (mostly top speeds); a common field-guide value, to confirm in a "
              "printed guide"}
