"""The artwork. Edit the drawings here: each symbol is one block, and '.' is see-through."""

# Colours, as positions in PALETTE.
GRASS = 0
GRASS_DARK = 1
DRY_GROUND = 2
DRY_GROUND_DARK = 3
MARSH = 4
MARSH_DARK = 5
FUR = 6
WHITE = 7
YELLOW = 8
PINK = 9
STEM = 10
WATER = 11
WILTED = 12
FADED = 13
DULL_WHITE = 14
DULL_YELLOW = 15

# 0xRRGGBB values, in the order above.
PALETTE = [
    0xA8C545,  # GRASS
    0x6F8A35,  # GRASS_DARK
    0x7A7672,  # DRY_GROUND
    0x5A5754,  # DRY_GROUND_DARK
    0x86B3A0,  # MARSH
    0x5C8A80,  # MARSH_DARK
    0x17171F,  # FUR
    0xFFFFFF,  # WHITE
    0xF2C81E,  # YELLOW
    0xF09A80,  # PINK
    0x3F5A2A,  # STEM
    0x2F7FE0,  # WATER
    0xA8743C,  # WILTED
    0xE0CFA6,  # FADED
    0xBCCFC6,  # DULL_WHITE
    0xB99B3C,  # DULL_YELLOW
]

SYMBOLS = {
    "K": FUR,
    "W": WHITE,
    "Y": YELLOW,
    "P": PINK,
    "S": STEM,
    "B": WATER,
    "D": WILTED,
    "F": FADED,
    "w": DULL_WHITE,
    "y": DULL_YELLOW,
}

BODY = [
    ".....SS....SS.....",
    "....KKSSSSSSKK....",
    ".KKKKKKSSSSKKKKKK.",
    ".KKKKKKKKKKKKKKKK.",
    ".KKKKKKKKKKKKKKKK.",
    ".KKKKKKKKKKKKKKKK.",
    "KKKKKKKKKKKKKKKKKK",
    "KKKKKKKKKKKKKKKKKK",
    "KKKKKKKKKKKKKKKKKK",
    "KKKKKKKKKKKKKKKKKK",
    "KKKKKKKKKKKKKKKKKK",
    "KKKKKKKKKKKKKKKKK.",
    "KKKKKKKKKKKKKKKKK.",
    ".KKKKKKKKKKKKKKK.K",
    "..KK.KK.KK.KKK..K.",
    ".K.K.K...K..K..K..",
]
# (left ear, right ear)
EARS = {
    "up": ([".KKK", ".KKK", ".KPK", ".KPP"], ["KKK.", "KKK.", "KPK.", "PPK."]),
    "folded": (["....", "KKKK", ".KKK", ".KPP"], ["....", "KKKK", "KKK.", "PPK."]),
}

_EYE_OPEN = [".WWW.", "WKKKW", "WKKKW", "WKKKW", ".WWW."]
_EYE_CLOSED = [".....", ".....", "WWWWW", ".....", "....."]
_EYE_ASLEEP = [".....", ".....", "W...W", ".WWW.", "....."]
_EYE_ASLEEP_LOW = [".....", ".....", ".....", "W...W", ".WWW."]
_EYE_SMILING = [".....", ".WWW.", "W...W", "W...W", "....."]
_EYE_WATERY = [".WWW.", "WKKKW", "WKWKW", "WBBBW", ".WWW."]
_EYE_SQUEEZED_LEFT = ["WW...", "..WW.", "....W", "..WW.", "WW..."]
_EYE_SQUEEZED_RIGHT = ["...WW", ".WW..", "W....", ".WW..", "...WW"]

# (left eye, right eye)
EYES = {
    "open": (_EYE_OPEN, _EYE_OPEN),
    "look_ahead": (_EYE_OPEN, _EYE_OPEN),
    "look_left": (_EYE_OPEN, _EYE_OPEN),
    "look_right": (_EYE_OPEN, _EYE_OPEN),
    "closed": (_EYE_CLOSED, _EYE_CLOSED),
    "asleep": (_EYE_ASLEEP, _EYE_ASLEEP),
    "asleep_low": (_EYE_ASLEEP_LOW, _EYE_ASLEEP_LOW),
    "smiling": (_EYE_SMILING, _EYE_SMILING),
    "watery": (_EYE_WATERY, _EYE_WATERY),
    "squeezed": (_EYE_SQUEEZED_LEFT, _EYE_SQUEEZED_RIGHT),
}

# A small shine shows where the pet is looking. Cells from the corner of the eye.
EYE_SHINE = ["WW", "WW"]
EYE_SHINE_POSITIONS = {"look_ahead": (4, 3), "look_left": (3, 3), "look_right": (5, 3)}

NOSE = ["P"]

# Flowers are drawn in single cells, half the size of a block, for finer detail.
FLOWER = [
    "..WWWWWW..",
    "..WWWWWW..",
    "WWWWYYWWWW",
    "WWWYYYYWWW",
    "WWWYYYYWWW",
    "WWWWYYWWWW",
    "..WWWWWW..",
    "..WWWWWW..",
]
# (cells from the stem to the left edge, drawing with its own bent stem)
DROOPING_FLOWERS = {
    "wilted": (
        0,
        [
            "..DDDDDD....",
            ".DDDDDDDD...",
            "DDD....DD...",
            "DD.....DD...",
            "DD...FFFFFF.",
            "DD..FFFFFFFF",
            "DD..FFFYYFFF",
            "DD..FF.YY.FF",
            "DD..F..YY..F",
        ]
        + ["DD"] * 9,
    ),
    "soggy": (
        -10,
        [
            "....SSSSSS..",
            "...SSSSSSSS.",
            "...SS....SSS",
            "...SS.....SS",
            ".WWWWWW...SS",
            "WWWWWWWW..SS",
            "WWWYYWWW..SS",
            "WW.YY.WW..SS",
            "W..YY..W..SS",
        ]
        + ["..........SS"] * 9,
    ),
}

_DAISY = [".W.", "WYW", ".W."]
_DULL_DAISY = [".w.", "wyw", ".w."]
_DEAD_DAISY = [".D.", "D.D", ".D."]
DAISY_POSITIONS = [(0, 4), (21, 6), (0, 19), (21, 19)]
TUFT_POSITIONS = [
    (4, 1),
    (5, 1),
    (17, 2),
    (18, 2),
    (6, 4),
    (19, 6),
    (1, 8),
    (2, 9),
    (22, 10),
    (0, 13),
    (1, 13),
    (22, 14),
    (23, 14),
    (1, 16),
    (22, 17),
    (1, 23),
    (2, 24),
    (21, 23),
    (20, 25),
]

# (ground colour, tuft colour, daisy drawing)
SCENES = {
    "lush": (GRASS, GRASS_DARK, _DAISY),
    "dry": (DRY_GROUND, DRY_GROUND_DARK, _DEAD_DAISY),
    "soaked": (MARSH, MARSH_DARK, _DULL_DAISY),
}

DROP = ["B", "B"]
RAIN_POSITIONS = [(3, 0), (17, 2), (20, 9), (1, 12), (22, 15), (2, 20)]
# Loose petals. The positions are in cells, one per step, or None while nothing is falling.
DRY_PETAL = ["FF..", "FFF.", ".FFF"]
DRY_PETAL_PATH = [
    None,
    None,
    None,
    (34, 12),
    (38, 14),
    (41, 17),
    (43, 21),
    (42, 25),
    (44, 29),
    (43, 33),
    (44, 37),
    (43, 41),
]
WET_PETAL = ["..WW", ".WWW", "WWW."]
WET_PETAL_PATH = [None, (13, 12), (8, 13), (4, 17), (2, 23), (3, 29), (1, 35), (2, 42)]
SNORE = ["WWWWW", "...WW", ".WWW.", "WW...", "WWWWW"]
# In cells, one list of positions per step, so that each Z floats up and a new one follows.
SNORE_POSITIONS = [[], [(34, 9)], [(36, 5)], [(38, 1), (34, 9)]]
# Drawn in single cells, like the flowers.
HEART = [
    ".PP.PP.",
    "PWPPPPP",
    "PPPPPPP",
    ".PPPPP.",
    "..PPP..",
    "...P...",
]
# (left edge in cells, steps ahead of the first heart)
HEART_STARTS = [(8, 0), (34, 4)]

GLYPHS = {
    "0": ["KKK", "K.K", "K.K", "K.K", "KKK"],
    "1": [".K.", "KK.", ".K.", ".K.", "KKK"],
    "2": ["KKK", "..K", "KKK", "K..", "KKK"],
    "3": ["KKK", "..K", ".KK", "..K", "KKK"],
    "4": ["K.K", "K.K", "KKK", "..K", "..K"],
    "5": ["KKK", "K..", "KKK", "..K", "KKK"],
    "6": ["KKK", "K..", "KKK", "K.K", "KKK"],
    "7": ["KKK", "..K", "..K", ".K.", ".K."],
    "8": ["KKK", "K.K", "KKK", "K.K", "KKK"],
    "9": ["KKK", "K.K", "KKK", "..K", "KKK"],
    "%": ["K.K", "..K", ".K.", "K..", "K.K"],
    "T": ["KKK", ".K.", ".K.", ".K.", ".K."],
    "O": ["KKK", "K.K", "K.K", "K.K", "KKK"],
    "W": ["K.K", "K.K", "KKK", "KKK", "K.K"],
    "E": ["KKK", "K..", "KK.", "K..", "KKK"],
    " ": ["...", "...", "...", "...", "..."],
}
