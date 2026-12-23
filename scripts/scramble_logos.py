"""Scramble the brand logos: shuffle each wordmark's letters, keep its look.

A brand's card shows its logo with the letters of its name moved around, so
the player sees the lettering, colours and emblem but cannot just read the
name; the reveal shows the real logo. Writes memi/static/logos/brands_scrambled/
<same file name>.png for every logo in memi/static/logos/brands/ whose letters
can be told apart. A logo with no letters to shuffle (a symbol, or joined-up
script) gets no scrambled copy, and its card shows the real logo.

Letters are the logo's separate shapes (a hole in a box counts, for letters cut
out of a background) that sit in a line at a similar height; an i's dot or an
accent goes with its letter; emblems wider or taller than the letters stay put.
SETTINGS below fixes the logos where that guess goes wrong.

Run from the repo root:

    uv run --python 3.13 --with pillow --with numpy --with scipy \\
        python scripts/scramble_logos.py [LOGO ...]
"""

import pathlib
import random
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parent.parent / "memi" / "static" / "logos"
SRC = ROOT / "brands"
OUT = ROOT / "brands_scrambled"

# Per logo (file name without .png):
#   skip: no scrambled copy (the guess goes wrong and nothing better works)
#   box: (x0, y0, x1, y1) as fractions of the picture: only shapes whose centre
#        is inside are letters
#   italic: slanted letters, whose boxes overlap though the letters do not
#   wide: how many times its height a letter may be wide (default 2.4), for
#         letters that touch and so count as one
#   order: the letters' new order, by hand, when every shuffle of a short
#          name reads badly
SETTINGS = {
    # an emblem beside or around the name
    "adobe": {"box": (0.3, 0, 1, 1)},
    "air_france": {"box": (0, 0, 0.86, 1)},
    "ana": {"box": (0, 0, 0.62, 1)},
    "chevrolet": {"box": (0, 0.6, 1, 1), "wide": 3},
    "cisco": {"box": (0, 0.55, 1, 1)},
    "citroën": {"box": (0, 0.75, 1, 1)},
    "delta_air_lines": {"box": (0.14, 0, 1, 1)},
    "dropbox": {"box": (0.25, 0, 1, 1)},
    "etihad_airways": {"box": (0, 0.45, 1, 1), "italic": True},
    "guinness": {"box": (0, 0.75, 1, 1)},
    "heineken": {"box": (0.12, 0, 0.95, 1)},
    "mazda": {"box": (0, 0.75, 1, 1)},
    "meta": {"box": (0.33, 0, 1, 1)},
    "microsoft": {"box": (0.28, 0, 1, 1)},
    "nissan": {"box": (0, 0.3, 1, 0.7)},
    "reddit": {"box": (0.3, 0, 1, 1)},
    "qatar_airways": {"box": (0, 0, 0.68, 0.62)},
    "slack": {"box": (0.3, 0, 1, 1)},
    "southwest_airlines": {"box": (0, 0, 0.88, 1)},
    "subaru": {"box": (0, 0.6, 1, 1)},
    "swiss_international": {"box": (0.3, 0, 1, 1)},
    "tesla": {"box": (0, 0.8, 1, 1)},
    # slanted lettering
    "finnair": {"italic": True},
    "iberia": {"italic": True, "box": (0, 0, 0.78, 1)},
    "paypal": {"italic": True},
    "puma": {"italic": True, "box": (0, 0.35, 0.86, 1)},
    # letters on a curve, joined up, overlapping by design, or cut out of
    # their background (and so too hard to move cleanly); stripes, not letters
    "adidas": {"skip": True},
    "alfa_romeo": {"skip": True},
    "armani": {"skip": True},
    "aston_martin": {"skip": True},
    "audi": {"skip": True},
    "coca-cola": {"skip": True},
    "nandos": {"skip": True},
    "subway": {"skip": True},
    "zara": {"skip": True},
    "klm": {"skip": True},
    "levis": {"skip": True},
    "vans": {"skip": True},
    # three letters have two shuffles, and one of them is rude
    "kfc": {"order": [2, 0, 1]},
    "sas": {"italic": True, "order": [2, 0, 1]},
}


def ink_mask(a):
    rgb, al = a[..., :3].astype(int), a[..., 3]
    if (al < 250).mean() > 0.05:
        return al > 40
    return (255 * 3 - rgb.sum(-1)) > 60


def comps_of(mask, kind):
    lab, _ = ndimage.label(mask)
    out = []
    for i, b in enumerate(ndimage.find_objects(lab)):
        m = lab[b] == i + 1
        if m.sum() > 12:
            out.append(
                {
                    "kind": kind,
                    "lab": lab,
                    "ids": [i + 1],
                    "y0": b[0].start,
                    "y1": b[0].stop,
                    "x0": b[1].start,
                    "x1": b[1].stop,
                    "area": int(m.sum()),
                }
            )
    return out


def h(g):
    return g["y1"] - g["y0"]


def w(g):
    return g["x1"] - g["x0"]


def components(a):
    mask = ink_mask(a)
    fg = comps_of(mask, "ink")
    # Letters cut out of a box (white on red): holes of a big shape, many to a box.
    filled = ndimage.binary_fill_holes(mask)
    holes = comps_of(filled & ~mask, "hole")
    # A letter's own counters (the hole in an o, the two in a B) are not
    # letters: only a shape with three or more holes, each small beside it,
    # is a box with letters cut out of it.
    inside = {}
    for hl in holes:
        par = [
            f
            for f in fg
            if f["x0"] <= hl["x0"]
            and f["x1"] >= hl["x1"]
            and f["y0"] <= hl["y0"]
            and f["y1"] >= hl["y1"]
        ]
        if par:
            p = min(par, key=lambda f: w(f) * h(f))
            if w(p) * h(p) > 6 * w(hl) * h(hl):
                inside.setdefault(id(p), []).append(hl)
    keep = [hl for hs in inside.values() if len(hs) >= 3 for hl in hs]
    return fg + keep


def lines(gs):
    """Union glyphs that share a band (vertical overlap) and sit near each other."""
    gs = sorted(gs, key=lambda g: g["x0"])
    par = list(range(len(gs)))

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i

    for i, a in enumerate(gs):
        for j in range(i + 1, len(gs)):
            b = gs[j]
            if b["x0"] - a["x1"] > 1.5 * max(h(a), h(b)):
                continue
            ov = min(a["y1"], b["y1"]) - max(a["y0"], b["y0"])
            if (
                ov > 0.5 * min(h(a), h(b))
                and max(h(a), h(b)) < 2.2 * min(h(a), h(b)) + 3
            ):
                par[find(i)] = find(j)
    groups = {}
    for i, g in enumerate(gs):
        groups.setdefault(find(i), []).append(g)
    return [sorted(v, key=lambda g: g["x0"]) for v in groups.values()]


def contains(a, b):
    cx, cy = (b["x0"] + b["x1"]) / 2, (b["y0"] + b["y1"]) / 2
    return a is not b and a["x0"] <= cx <= a["x1"] and a["y0"] <= cy <= a["y1"]


def plan(a, box=None, italic=False, wide=2.4):
    cs = components(a)
    if box:
        H, W = a.shape[:2]
        x0, y0, x1, y1 = box[0] * W, box[1] * H, box[2] * W, box[3] * H
        cs = [
            c
            for c in cs
            if x0 <= (c["x0"] + c["x1"]) / 2 <= x1
            and y0 <= (c["y0"] + c["y1"]) / 2 <= y1
        ]
    # frames (a ring around text, a box behind cut-out letters) are never letters
    cs = [c for c in cs if sum(contains(c, o) for o in cs) < 2]
    # an i's dot, an accent: a small piece right above/below a bigger one, and a
    # letter drawn in two pieces, one inside the other: merge them
    cs.sort(key=lambda c: -c["area"])
    glyphs = []
    for c in cs:
        for g in glyphs:
            ov = min(g["x1"], c["x1"]) - max(g["x0"], c["x0"])
            gap = max(g["y0"] - c["y1"], c["y0"] - g["y1"])
            within = (
                g["x0"] <= c["x0"]
                and c["x1"] <= g["x1"]
                and g["y0"] <= c["y0"]
                and c["y1"] <= g["y1"]
            )
            if c["kind"] == g["kind"] and (
                within
                or (
                    ov > 0.5 * w(c)
                    and h(c) < 0.5 * h(g)
                    and gap < 0.6 * h(g)
                    and w(c) < 1.5 * w(g)
                )
            ):
                g.setdefault("extra", []).append(c)
                for k, f in (("x0", min), ("y0", min), ("x1", max), ("y1", max)):
                    g[k] = f(g[k], c[k])
                g["core_h"] = g.get("core_h", h(g))
                break
        else:
            glyphs.append(dict(c))
    rows = []
    for ln in lines(glyphs):
        if len(ln) < 3:
            continue
        H = float(np.median([g.get("core_h", h(g)) for g in ln]))
        # trim emblems at the ends: much wider/taller, or set apart by a big gap

        def odd(g, H=H):
            return w(g) > wide * H or g.get("core_h", h(g)) > 1.7 * H

        while ln and odd(ln[0]):
            ln = ln[1:]
        while ln and odd(ln[-1]):
            ln = ln[:-1]
        if len(ln) < 3:
            continue
        gaps = [ln[i + 1]["x0"] - ln[i]["x1"] for i in range(len(ln) - 1)]
        mg = float(np.median(gaps))
        if gaps[0] > max(3 * mg, 0.6 * H) and len(ln) > 3:
            ln = ln[1:]
            gaps = gaps[1:]
        if gaps[-1] > max(3 * mg, 0.6 * H) and len(ln) > 3:
            ln = ln[:-1]
            gaps = gaps[:-1]
        # overlapping letters (script, kerned pairs) cannot be pulled apart
        if not italic and sum(gp < -0.3 * H for gp in gaps) >= 2:
            continue
        # split at emblems in the middle; each run shuffles on its own
        run = []
        for g in ln + [None]:
            if g is None or odd(g):
                if len(run) >= 3:
                    rows.append(run)
                run = []
            else:
                run.append(g)
    return rows


def pixels(g):
    lab = g["lab"]
    sl = (slice(g["y0"], g["y1"]), slice(g["x0"], g["x1"]))
    m = np.zeros(lab[sl].shape, bool)
    for c in [g] + g.get("extra", []):
        m |= np.isin(c["lab"][sl], c["ids"])
    return sl, m


def bg_colour(a, sl, m):
    ring = ndimage.binary_dilation(m, iterations=3) & ~ndimage.binary_dilation(
        m, iterations=1
    )
    px = a[sl][ring]
    return (
        np.median(px, axis=0).astype(np.uint8)
        if len(px)
        else np.array([255, 255, 255, 0], np.uint8)
    )


def order_for(n, rng):
    best, score = None, 1e9
    for _ in range(400):
        o = list(range(n))
        rng.shuffle(o)
        s = sum(o[i] == i for i in range(n)) * 3 + sum(
            o[i + 1] == o[i] + 1 for i in range(n - 1)
        )
        if s < score:
            best, score = o, s
    return best


def shuffle(path, out, settings):
    """Write the scrambled logo to out; return how many letters moved."""
    a = np.array(Image.open(path).convert("RGBA"))
    res = a.copy()
    rng = random.Random(1)
    italic = settings.get("italic", False)
    rows = plan(a, settings.get("box"), italic, settings.get("wide", 2.4))
    for r in rows:
        pieces = []
        for g in r:
            sl, m = pixels(g)
            m = ndimage.binary_dilation(m, iterations=1)
            pieces.append((g, a[sl].copy(), m))
        for g, _, m in pieces:
            sl = (slice(g["y0"], g["y1"]), slice(g["x0"], g["x1"]))
            res[sl][m] = bg_colour(a, sl, m)
        # Word spaces stay where they were; between letters, one even gap, so
        # a wide letter never lands on its neighbour.
        H = float(np.median([g.get("core_h", h(g)) for g in r]))
        gaps = [r[i + 1]["x0"] - r[i]["x1"] for i in range(len(r) - 1)]
        tight = [gp for gp in gaps if gp <= 0.45 * H]
        even = round(float(np.median(tight))) if tight else 1
        if not italic:
            even = max(1, even)
        while True:
            spaced = [gp if gp > 0.45 * H else even for gp in gaps]
            width = sum(w(g) for g in r) + sum(spaced)
            if width <= res.shape[1] or even <= -H:
                break
            even -= 1  # a wordmark that fills the picture: close up a little
        gaps = spaced
        # keep the line centred where it was, inside the picture
        x = round((r[0]["x0"] + r[-1]["x1"] - width) / 2)
        x = min(max(x, 0), res.shape[1] - width)
        order = settings.get("order") or order_for(len(r), rng)
        for slot, o in enumerate(order):
            g, px, m = pieces[o]
            gw = w(g)
            if x < 0 or x + gw > res.shape[1]:
                return 0
            sl = (slice(g["y0"], g["y1"]), slice(x, x + gw))
            res[sl][m] = px[m]
            x += gw + (gaps[slot] if slot < len(gaps) else 0)
    if rows:
        Image.fromarray(res).save(out)
    return sum(len(r) for r in rows)


def main():
    OUT.mkdir(exist_ok=True)
    names = sys.argv[1:] or sorted(p.stem for p in SRC.glob("*.png"))
    for name in names:
        s = SETTINGS.get(name, {})
        out = OUT / f"{name}.png"
        n = 0 if s.get("skip") else shuffle(SRC / f"{name}.png", out, s)
        if not n:
            out.unlink(missing_ok=True)
        print(name, n or "-")


if __name__ == "__main__":
    main()
