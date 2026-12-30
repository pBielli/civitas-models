#!/usr/bin/env python3
"""Builds the models of this catalogue from their descriptions, with index.json and the previews.
Needs: pip install nbtlib pillow.  Run: python3 tools/make.py"""
import json, os, re
from nbtlib import File, Compound, List, Int, String
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_VERSION = 3465  # 1.20.1


class Model:
    def __init__(self, w, h, l):
        self.size, self.b = (w, h, l), {}

    def set(self, x, y, z, s):
        w, h, l = self.size
        assert 0 <= x < w and 0 <= y < h and 0 <= z < l, (x, y, z, s)
        self.b[x, y, z] = s

    def fill(self, x0, y0, z0, x1, y1, z1, s):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    self.set(x, y, z, s)

    def walls(self, x0, y0, z0, x1, y1, z1, s):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    self.fill(x, y0, z, x, y1, z, s)

    def air(self):  # what is empty inside the box is dug free
        w, h, l = self.size
        for x in range(w):
            for y in range(1, h):
                for z in range(l):
                    self.b.setdefault((x, y, z), "air")

    def door(self, x, y, z, wood, facing, hinge="left"):
        for i, half in enumerate(("lower", "upper")):
            self.set(x, y + i, z, f"{wood}_door[facing={facing},half={half},hinge={hinge},open=false,powered=false]")

    def bed(self, x, y, z, colour, facing):  # x y z: the foot
        dx, dz = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[facing]
        self.set(x, y, z, f"{colour}_bed[facing={facing},occupied=false,part=foot]")
        self.set(x + dx, y, z + dz, f"{colour}_bed[facing={facing},occupied=false,part=head]")

    def gable(self, x0, x1, z0, z1, y, wood, end):
        """A roof with its ridge along z; the triangles at both ends filled with `end`, one block in."""
        k = 0
        while x0 + k <= x1 - k:
            a, b = x0 + k, x1 - k
            for z in range(z0, z1 + 1):
                if a == b:
                    self.set(a, y + k, z, f"{wood}_slab[type=bottom,waterlogged=false]")
                else:
                    self.set(a, y + k, z, stairs(wood, "east"))
                    self.set(b, y + k, z, stairs(wood, "west"))
            for z in (z0 + 1, z1 - 1):
                for x in range(a + 1, b):
                    self.set(x, y + k, z, end)
            k += 1

    def save(self, name):
        states, index, blocks = [], {}, []
        for (x, y, z), s in sorted(self.b.items(), key=lambda e: (e[0][1], e[0][2], e[0][0])):
            if s not in index:
                index[s] = len(states)
                m = re.match(r"([a-z_:]+)(?:\[(.*)\])?$", s)
                c = Compound({"Name": String("minecraft:" + m[1])})
                if m[2]:
                    c["Properties"] = Compound({k: String(v) for k, v in (p.split("=") for p in m[2].split(","))})
                states.append(c)
            blocks.append(Compound({"pos": List[Int]([Int(x), Int(y), Int(z)]), "state": Int(index[s])}))
        File({"DataVersion": Int(DATA_VERSION), "size": List[Int]([Int(i) for i in self.size]),
              "palette": List[Compound](states), "blocks": List[Compound](blocks), "entities": List[Compound]([])},
             gzipped=True).save(os.path.join(HERE, "models", name + ".nbt"))


def stairs(m, facing, half="bottom"):
    return f"{m}_stairs[facing={facing},half={half},shape=straight,waterlogged=false]"


def log(m, axis="y"):
    return f"{m}_log[axis={axis}]"


LAMP = "lantern[hanging=true,waterlogged=false]"
STAND = "lantern[hanging=false,waterlogged=false]"


def pane(axis):
    ns, ew = ("true", "false") if axis == "z" else ("false", "true")
    return f"glass_pane[east={ew},north={ns},south={ns},waterlogged=false,west={ew}]"


# ---------------------------------------------------------------- the models; every front looks south (z largest)

def miners_cottage():
    m = Model(9, 9, 10)
    m.fill(1, 0, 1, 7, 0, 7, "cobblestone"); m.fill(2, 0, 2, 6, 0, 6, "spruce_planks")
    m.walls(1, 1, 1, 7, 1, 7, "cobblestone"); m.walls(1, 2, 1, 7, 3, 7, "white_terracotta")
    for x in (1, 7):
        for z in (1, 7): m.fill(x, 1, z, x, 3, z, log("spruce"))
    m.gable(0, 8, 0, 8, 4, "dark_oak", "spruce_planks")
    for z in (1, 7): m.set(4, 5, z, pane("x"))
    for x in (1, 7): m.set(x, 2, 4, pane("z"))
    m.set(3, 2, 1, pane("x")); m.set(5, 2, 1, pane("x")); m.set(2, 2, 7, pane("x")); m.set(6, 2, 7, pane("x"))
    m.door(4, 1, 7, "spruce", "north"); m.set(4, 0, 8, "cobblestone"); m.set(4, 0, 9, "gravel")
    m.bed(2, 1, 3, "brown", "north"); m.bed(6, 1, 3, "brown", "north")
    m.set(4, 1, 2, "furnace[facing=south,lit=false]"); m.set(3, 1, 2, "crafting_table"); m.set(5, 1, 2, "barrel[facing=up,open=false]")
    m.set(2, 1, 6, "potted_fern"); m.set(4, 4, 4, f"spruce_planks"); m.set(4, 3, 4, LAMP)
    m.air(); return m


def dovecote():
    m = Model(7, 13, 7)
    ring = [(x, z) for x in range(7) for z in range(7) if 6 < (x - 3) ** 2 + (z - 3) ** 2 < 14]
    inner = [(x, z) for x in range(7) for z in range(7) if (x - 3) ** 2 + (z - 3) ** 2 <= 6]
    for x, z in ring + inner: m.set(x, 0, z, "stone_bricks")
    for y in range(1, 9):
        for x, z in ring: m.set(x, y, z, "bricks" if y in (4, 8) else "stone_bricks" if y < 4 else "smooth_sandstone")
    for y in (5, 6, 7):  # the holes the birds come and go by
        for x, z in ((3, 0), (3, 6), (0, 3), (6, 3)):
            if y != 6: m.set(x, y, z, "air")
    for x, z in inner: m.set(x, 4, z, "oak_planks")
    for y in range(1, 5): m.set(3, y, 1, "ladder[facing=south,waterlogged=false]")
    m.door(3, 1, 6, "oak", "north")
    for x, z in ((2, 2), (4, 2), (2, 4), (4, 4)): m.set(x, 5, z, "hay_block[axis=y]")
    for k, r in enumerate((14, 6, 2, 0)):
        for x in range(7):
            for z in range(7):
                if (x - 3) ** 2 + (z - 3) ** 2 <= r: m.set(x, 9 + k, z, "bricks" if r else "lightning_rod[facing=up,powered=false,waterlogged=false]")
    m.set(3, 3, 3, LAMP); m.air(); return m


def greenhouse():
    m = Model(9, 6, 13)
    m.fill(0, 0, 0, 8, 0, 12, "stone_bricks"); m.walls(0, 1, 0, 8, 1, 12, "stone_bricks")
    m.fill(1, 0, 1, 3, 0, 11, "farmland[moisture=7]"); m.fill(5, 0, 1, 7, 0, 11, "farmland[moisture=7]")
    m.fill(2, 0, 1, 2, 0, 11, "water[level=0]"); m.fill(6, 0, 1, 6, 0, 11, "water[level=0]")
    for z in range(1, 12):
        for x, c in ((1, "carrots"), (3, "potatoes"), (5, "beetroots"), (7, "wheat")):
            m.set(x, 1, z, f"{c}[age={3 if c == 'beetroots' else 7}]")
    for y in (2, 3): m.walls(0, y, 0, 8, y, 12, "glass")
    for x in (0, 8):
        for z in (0, 4, 8, 12): m.fill(x, 1, z, x, 3, z, log("stripped_birch"))
    for z in range(13):
        post = z % 4 == 0
        for x in (1, 2, 6, 7): m.set(x, 4, z, log("stripped_birch", "x") if post else "glass")
        for x in (3, 4, 5): m.set(x, 5, z, log("stripped_birch", "x") if post else "glass")
    for z in (0, 12): m.fill(3, 4, z, 5, 4, z, "glass")
    m.door(4, 1, 12, "birch", "north"); m.set(4, 4, 4, LAMP); m.set(4, 4, 8, LAMP)
    m.set(4, 1, 1, "composter[level=4]"); m.air(); return m


def wash_house():
    m = Model(9, 9, 7)
    m.fill(0, 0, 0, 8, 0, 6, "polished_andesite"); m.fill(2, 0, 2, 6, 0, 4, "smooth_stone")
    m.walls(1, 1, 1, 7, 1, 5, "stone_bricks"); m.fill(2, 1, 2, 6, 1, 4, "water[level=0]")
    for x in (0, 4, 8):
        for z in (0, 6): m.set(x, 1, z, "stone_bricks"); m.fill(x, 2, z, x, 3, z, log("stripped_oak"))
    m.fill(0, 4, 0, 8, 4, 0, log("oak", "x")); m.fill(0, 4, 6, 8, 4, 6, log("oak", "x"))
    for x in (0, 8): m.fill(x, 4, 1, x, 4, 5, log("oak", "z"))
    for k in range(3):
        for x in range(9):
            m.set(x, 5 + k, k, stairs("brick", "south")); m.set(x, 5 + k, 6 - k, stairs("brick", "north"))
        for x in (0, 8):
            for z in range(k + 1, 6 - k): m.set(x, 5 + k, z, "oak_planks")
    for x in range(9): m.set(x, 8, 3, "brick_slab[type=bottom,waterlogged=false]"); m.set(x, 7, 3, "oak_planks")
    m.fill(1, 4, 3, 7, 4, 3, log("oak", "x"))
    m.set(3, 3, 3, LAMP); m.set(5, 3, 3, LAMP); m.air(); return m


def garden_pavilion():
    m = Model(9, 8, 9)
    for x in range(9):
        for z in range(9):
            d = (x - 4) ** 2 + (z - 4) ** 2
            if d <= 20: m.set(x, 0, z, "polished_diorite" if d > 9 else "smooth_quartz")
    posts = [(1, 2), (2, 1), (6, 1), (7, 2), (1, 6), (2, 7), (6, 7), (7, 6)]
    for x, z in posts: m.fill(x, 1, z, x, 3, z, "quartz_pillar[axis=y]")
    for x in range(9):
        for z in range(9):
            d = (x - 4) ** 2 + (z - 4) ** 2
            if 9 < d <= 20: m.set(x, 4, z, "smooth_quartz")
            if d <= 13: m.set(x, 5, z, "oxidized_cut_copper") if d > 5 else None
            if d <= 5: m.set(x, 6, z, "oxidized_cut_copper")
    m.set(4, 7, 4, "end_rod[facing=up]"); m.set(4, 5, 4, LAMP)
    m.set(4, 1, 4, "chiseled_quartz_block"); m.set(4, 2, 4, "potted_flowering_azalea_bush")
    for x, f in ((2, "west"), (6, "east")): m.fill(x, 1, 3, x, 1, 5, stairs("quartz", f))
    m.air(); return m


def smithy():
    m = Model(11, 9, 9)
    m.fill(0, 0, 0, 10, 0, 8, "cobblestone"); m.fill(1, 0, 1, 5, 0, 7, "spruce_planks")
    m.walls(0, 1, 1, 6, 3, 7, "stone_bricks")
    for x in (0, 6):
        for z in (1, 7): m.fill(x, 1, z, x, 3, z, log("dark_oak"))
    m.door(3, 1, 7, "dark_oak", "north"); m.door(6, 1, 5, "dark_oak", "west")
    m.set(1, 2, 7, pane("x")); m.set(5, 2, 7, pane("x")); m.set(0, 2, 3, pane("z")); m.set(0, 2, 5, pane("z"))
    m.bed(1, 1, 3, "red", "north"); m.set(5, 1, 2, "chest[facing=south,type=single,waterlogged=false]"); m.set(4, 1, 2, "smithing_table"); m.set(3, 3, 4, LAMP)
    # the open forge
    for z in (1, 7): m.fill(10, 1, z, 10, 3, z, log("dark_oak"))
    m.fill(7, 1, 1, 9, 1, 1, "bricks"); m.set(8, 1, 1, "blast_furnace[facing=south,lit=false]"); m.fill(7, 2, 1, 9, 3, 1, "bricks")
    m.set(8, 1, 4, "anvil[facing=east]"); m.set(9, 1, 6, "water_cauldron[level=3]"); m.set(10, 1, 4, "grindstone[face=floor,facing=west]")
    m.fill(0, 4, 1, 10, 4, 1, log("dark_oak", "x")); m.fill(0, 4, 7, 10, 4, 7, log("dark_oak", "x"))
    m.fill(0, 4, 2, 10, 4, 6, "spruce_planks"); m.set(8, 3, 4, LAMP)
    for k in range(4):
        for x in range(11):
            m.set(x, 4 + k, k, stairs("deepslate_tile", "south")); m.set(x, 4 + k, 8 - k, stairs("deepslate_tile", "north"))
        for x in (0, 10):
            for z in range(k + 1, 8 - k): m.set(x, 4 + k, z, "stone_bricks")
    for x in range(11): m.set(x, 8, 4, "deepslate_tile_slab[type=bottom,waterlogged=false]"); m.set(x, 7, 4, "spruce_planks")
    m.fill(8, 4, 1, 8, 8, 1, "bricks"); m.air(); return m


MODELS = [
    ("miners-cottage", "Miner's cottage", "Casa del minatore", "HOUSE_SMALL", miners_cottage),
    ("smithy", "Smithy with an open forge", "Fucina con forgia aperta", "WORKSHOP", smithy),
    ("dovecote", "Dovecote", "Colombaia", "DECOR", dovecote),
    ("greenhouse", "Greenhouse", "Serra", "FARM", greenhouse),
    ("wash-house", "Wash house", "Lavatoio", "OTHER", wash_house),
    ("garden-pavilion", "Garden pavilion", "Padiglione da giardino", "DECOR", garden_pavilion),
]

COLOURS = {"cobblestone": 0x7f7f7f, "spruce": 0x73552f, "dark_oak": 0x43301a, "white_terracotta": 0xd1b1a1, "glass": 0xb8dce6, "brown": 0x724728, "red": 0xa12722,
           "furnace": 0x6a6a6a, "crafting": 0x9a6b3c, "barrel": 0x86643a, "lantern": 0xf0b050, "stone_bricks": 0x7a797a, "brick": 0x96604f, "sandstone": 0xdfd6aa, "oak": 0xa2824e,
           "ladder": 0x8a6a3a, "hay": 0xb8980f, "lightning": 0xc06a4a, "farmland": 0x5a3a20, "water": 0x3f62d8, "carrots": 0xe07a1a, "potatoes": 0x6a9a3a, "beetroots": 0x9a3040,
           "wheat": 0xd8b84a, "birch": 0xc4b37b, "composter": 0x70461f, "andesite": 0x848684, "smooth_stone": 0x9e9e9e, "diorite": 0xc0c1c2, "quartz": 0xece6df, "copper": 0x4f997d,
           "end_rod": 0xf4e8d8, "azalea": 0xc060b0, "potted": 0x4a8a3a, "gravel": 0x837f7e, "chest": 0xa37229, "smithing": 0x393b46, "blast": 0x515051, "anvil": 0x444444,
           "cauldron": 0x4a494a, "grindstone": 0x8d8d8d, "deepslate": 0x363637}


def colour(s):
    n = s.split("[")[0]
    best = max((k for k in COLOURS if k in n), key=len, default=None)
    assert best, "no colour for " + n
    v = COLOURS[best]
    return v >> 16, v >> 8 & 255, v & 255


def preview(m, name):
    T = 14
    w, h, l = m.size
    im = Image.new("RGBA", ((w + l) * T + 20, (w + l) * T // 2 + h * T + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    for (x, y, z), s in sorted(m.b.items(), key=lambda e: (e[0][0] + e[0][2] + e[0][1], e[0][1])):
        if s == "air": continue
        low = "slab" in s or "farmland" in s
        top = T // 2 if "slab" in s else T
        thin = any(k in s for k in ("door", "pane", "ladder", "lantern", "carrots", "wheat", "potatoes", "beet", "rod"))
        px, py = 10 + (x - z + l) * T, 10 + (x + z) * T // 2 + (h - y) * T
        c = colour(s); a = 120 if "glass" in s else 255
        f = lambda k: tuple(min(255, int(v * k)) for v in c) + (a,)
        t = py - top
        if thin and a == 255 and "door" not in s:
            d.ellipse((px - 4, py - 4, px + 4, py + 6), fill=f(1)); continue
        d.polygon([(px, t), (px + T, t + T // 2), (px, t + T), (px - T, t + T // 2)], fill=f(1.1))
        d.polygon([(px - T, t + T // 2), (px, t + T), (px, py + T), (px - T, py + T // 2)], fill=f(.85))
        d.polygon([(px + T, t + T // 2), (px, t + T), (px, py + T), (px + T, py + T // 2)], fill=f(.65))
    im.save(os.path.join(HERE, "previews", name + ".png"))


if __name__ == "__main__":
    index = []
    for name, en, it, kind, build in MODELS:
        m = build()
        m.save(name); preview(m, name)
        index.append({"name": en, "name_it": it, "author": "pBielli/civitas-models", "licence": "CC0-1.0", "kind": kind,
                      "size": list(m.size), "minecraft": "1.20.1", "mods": [], "file": f"models/{name}.nbt", "preview": f"previews/{name}.png"})
        print(name, m.size, sum(s != "air" for s in m.b.values()))
    with open(os.path.join(HERE, "index.json"), "w") as f:
        json.dump({"format": 1, "models": index}, f, indent=2, ensure_ascii=False); f.write("\n")
