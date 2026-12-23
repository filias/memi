"""Scramble the brand logos: new letters in the logo's own style.

A brand's card shows its logo with every letter of the name replaced by a
different one, drawn in the font that looks most like the logo's lettering, in
the same colour, size and place; emblems stay as they are. The player sees the
style but not the name; the reveal shows the real logo. Writes
memi/static/logos/brands_scrambled/<same file name>.png for every logo in
memi/static/logos/brands/ whose letters can be told apart. A logo with no
letters to replace (a symbol, joined-up script) gets no scrambled copy, and its
card shows the real logo.

Letters are the logo's separate shapes (a hole in a box counts, for letters cut
out of a background) that sit in a line at a similar height; an i's dot or an
accent goes with its letter; emblems wider or taller than the letters stay put.
SETTINGS below fixes the logos where that guess goes wrong.

The font: every face installed on this Mac draws A-Z and a-z, and the face
whose letters best overlap the logo's (shape and proportions) is used. Each
logo letter is read as the face letter it most looks like; the new one keeps
its case and height (capital, x-height or descender) and about its width, and
is never a letter of the brand's name. The fonts make this a macOS script.

Run from the repo root:

    uv run --python 3.13 --with pillow --with numpy --with scipy \\
        python scripts/scramble_logos.py [LOGO ...]

Look at the results: the new letters are random, and could spell something.
"""

import glob
import pathlib
import random
import re
import string
import sys
import unicodedata

import numpy as np
from PIL import Image, ImageDraw, ImageFont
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
    "shopify": {"box": (0.27, 0, 1, 1)},
    "swiss_international": {"box": (0.3, 0, 1, 1)},
    "toyota": {"box": (0.22, 0, 1, 1)},
    # slanted lettering
    "finnair": {"italic": True},
    "iberia": {"italic": True, "box": (0, 0, 0.78, 1)},
    "paypal": {"italic": True},
    "puma": {"italic": True, "box": (0, 0.35, 0.86, 1)},
    "sas": {"italic": True},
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
    "tesla": {"skip": True},
    "zara": {"skip": True},
    "klm": {"skip": True},
    "levis": {"skip": True},
    "vans": {"skip": True},
    "häagen-dazs": {"skip": True},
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
    # letter drawn in two pieces, one inside the other: merge them. A piece in a
    # line of letters is a letter itself, not the accent of an emblem above it.
    for ln in lines(cs):
        for c in ln:
            c["in_line"] = len(ln) >= 3
    cs.sort(key=lambda c: -c["area"])
    glyphs = []
    for c in cs:
        for g in glyphs:
            if c["in_line"] and not g["in_line"]:
                continue
            ov = min(g["x1"], c["x1"]) - max(g["x0"], c["x0"])
            gap = max(g["y0"] - c["y1"], c["y0"] - g["y1"])
            within = (
                g["x0"] <= c["x0"]
                and c["x1"] <= g["x1"]
                and g["y0"] <= c["y0"]
                and c["y1"] <= g["y1"]
            )
            if within or (
                c["kind"] == g["kind"]
                and ov > 0.5 * w(c)
                and h(c) < 0.5 * h(g)
                and gap < 0.6 * h(g)
                and w(c) < 1.5 * w(g)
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
    # Two letters on their own make a line only beside a longer line of the
    # same height (the second row of a stacked name).
    heights = [float(np.median([h(g) for g in r])) for r in rows]
    for ln in lines(glyphs):
        if len(ln) != 2:
            continue
        h0, h1 = sorted(h(g) for g in ln)
        if h1 <= 1.25 * h0 and any(abs((h0 + h1) / 2 - x) < 0.15 * x for x in heights):
            rows.append(ln)
    return rows


# -- The font: every installed face's letters, to match the logo's against --

FONT_DIRS = (
    "/System/Library/Fonts",
    "/System/Library/Fonts/Supplemental",
    "/Library/Fonts",
)
# Faces with no Latin letters of their own, or ones no logo is set in.
NOT_LATIN = re.compile(
    r"Braille|Emoji|Symbol|LastResort|Keyboard|Webdings|Wingdings|Dingbats|Ornaments"
    r"|SFCamera|Hiragino|ヒラギノ|STHeiti|CJK|AquaKana|Mono|Courier|Menlo|Monaco"
    r"|Andale|Silom|Sana|NISC|Kokonor|Farisi|Mishafi|Zapfino|Apple Chancery",
    re.IGNORECASE,
)
LETTERS = string.ascii_uppercase + string.ascii_lowercase
SAME_BOTH_CASES = set("cosuvwxzCOSUVWXZ") | {"l", "I"}
N = 32  # letters compare as N x N masks


def ink_of(ft, ch):
    """A letter's ink at this size, and its top and bottom from the baseline."""
    left, top, right, bottom = ft.getbbox(ch, anchor="ls")
    if right - left < 2 or bottom - top < 2:
        return None
    im = Image.new("L", (right - left + 4, bottom - top + 4), 0)
    ImageDraw.Draw(im).text((2 - left, 2 - top), ch, font=ft, fill=255, anchor="ls")
    a = np.array(im)
    ys, xs = np.nonzero(a > 60)
    if not len(xs):
        return None
    return (
        a[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1],
        top + ys.min() - 2,
        top + ys.max() - 2,
    )


class Bank:
    """A-Z a-z in every face: masks, widths and heights in cap heights."""

    def __init__(self):
        self.faces, masks, rows, seen = [], [], [], set()
        files = sorted(
            {
                f
                for d in FONT_DIRS
                for ext in ("ttf", "ttc", "otf")
                for f in glob.glob(f"{d}/*.{ext}")
            }
        )
        for path in files:
            if NOT_LATIN.search(path):
                continue
            for index in range(64):
                try:
                    ft = ImageFont.truetype(path, 120, index=index)
                except OSError:
                    break
                name = " ".join(ft.getname())
                if name in seen or NOT_LATIN.search(name):
                    continue
                inks = {ch: ink_of(ft, ch) for ch in LETTERS}
                # a face without Latin letters draws them all as one box
                if any(v is None for v in inks.values()) or np.array_equal(
                    inks["A"][0], inks["B"][0]
                ):
                    continue
                seen.add(name)
                cap = -inks["H"][1]
                self.faces.append((path, index, name, cap))
                for ch, (ink, top, bottom) in inks.items():
                    small = (
                        np.array(Image.fromarray(ink).resize((N, N), Image.BILINEAR))
                        > 100
                    )
                    masks.append(small.ravel())
                    rows.append(
                        (
                            len(self.faces) - 1,
                            ch,
                            ink.shape[1] / cap,
                            -top / cap,
                            bottom / cap,
                        )
                    )
        self.masks = np.array(masks, np.float32)
        self.size = self.masks.sum(1)
        self.face = np.array([r[0] for r in rows])
        self.ch = np.array([r[1] for r in rows])
        self.width = np.array([r[2] for r in rows])
        self.up = np.array([r[3] for r in rows])
        self.down = np.array([r[4] for r in rows])
        self.aspect = self.width / np.maximum(self.up + self.down, 1e-3)

    def scores(self, g, ids):
        """How much each of these face letters looks like glyph g."""
        _, m = pixels(g)
        gm = (
            np.array(
                Image.fromarray((m * 255).astype(np.uint8)).resize(
                    (N, N), Image.BILINEAR
                )
            )
            > 100
        ).ravel()
        gm = gm.astype(np.float32)
        inter = self.masks[ids] @ gm
        iou = inter / (self.size[ids] + gm.sum() - inter + 1e-6)
        aspect = w(g) / max(h(g), 1)
        return iou - 0.3 * np.abs(np.log(np.maximum(self.aspect[ids], 1e-3) / aspect))

    def best_face(self, glyphs):
        everything = np.arange(len(self.ch))
        total = np.zeros(len(self.faces))
        for g in glyphs:
            best = np.full(len(self.faces), -9.0)
            np.maximum.at(best, self.face, self.scores(g, everything))
            total += best
        return int(np.argmax(total))

    def kind(self, i):
        """capital/ascender, x-height or descender."""
        if self.down[i] > 0.12:
            return "desc"
        return "tall" if self.up[i] > 0.85 else "x"


# -- Drawing --


def pixels(g):
    lab = g["lab"]
    sl = (slice(g["y0"], g["y1"]), slice(g["x0"], g["x1"]))
    m = np.zeros(lab[sl].shape, bool)
    for c in [g, *g.get("extra", [])]:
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


def erase(res, y0, y1, x0, x1, m):
    """Paint over mask m (in the box y0:y1, x0:x1) with what is around it now."""
    pad = 3
    Y0, Y1, X0, X1 = (
        max(0, y0 - pad),
        min(res.shape[0], y1 + pad),
        max(0, x0 - pad),
        min(res.shape[1], x1 + pad),
    )
    big = np.zeros((Y1 - Y0, X1 - X0), bool)
    big[y0 - Y0 : y1 - Y0, x0 - X0 : x1 - X0] = m
    big = ndimage.binary_dilation(big, iterations=2)  # and the soft edge around it
    sl = (slice(Y0, Y1), slice(X0, X1))
    res[sl][big] = bg_colour(res, sl, big)


def scramble(path, out, settings, bank):
    """Write the logo with new letters to out; return the new text, or None."""
    a = np.array(Image.open(path).convert("RGBA"))
    rows = plan(
        a, settings.get("box"), settings.get("italic", False), settings.get("wide", 2.4)
    )
    if not rows:
        return None
    face = bank.best_face([g for r in rows for g in r])
    font_path, index, _, cap120 = bank.faces[face]
    ids = np.nonzero(bank.face == face)[0]
    stem = (
        unicodedata.normalize("NFKD", path.stem)
        .encode("ascii", "ignore")
        .decode()
        .lower()
    )
    rng = random.Random(path.stem)
    res = a.copy()
    layer = Image.new("RGBA", (a.shape[1], a.shape[0]), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    words = []
    for r in rows:
        # what each letter is, and the size and baseline that put the face's
        # letters where the logo has them
        reads = [ids[int(np.argmax(bank.scores(g, ids)))] for g in r]
        cap = float(
            np.median([h(g) / (bank.up[i] + bank.down[i]) for g, i in zip(r, reads)])
        )
        base = float(
            np.median([g["y1"] - bank.down[i] * cap for g, i in zip(r, reads)])
        )
        size = max(6, round(120 * cap / cap120))
        # the line's case throughout, a capital only where a word starts;
        # letters alike in both cases don't count towards it
        sure = [
            bank.ch[i].isupper() for i in reads if bank.ch[i] not in SAME_BOTH_CASES
        ]
        upper = sum(sure) * 2 >= len(sure) if sure else True
        starts = {0} | {
            k + 1 for k in range(len(r) - 1) if r[k + 1]["x0"] - r[k]["x1"] > 0.45 * cap
        }
        picks, used = [], set()
        for k, (g, i) in enumerate(zip(r, reads)):
            sl, m = pixels(g)
            colour = tuple(int(v) for v in np.median(a[sl][m], axis=0))
            capital = upper or (
                k in starts
                and bank.ch[i].isupper()
                and bank.ch[i] not in SAME_BOTH_CASES
            )
            cand = [
                j
                for j in ids
                if bank.ch[j].isupper() == capital and bank.ch[j].lower() not in stem
            ]
            same_kind = [j for j in cand if bank.kind(j) == bank.kind(i)]
            cand = same_kind or cand
            cand.sort(
                key=lambda j: (
                    abs(np.log(bank.width[j] * cap / max(w(g), 1)))
                    + 0.4 * (bank.ch[j] in used)
                )
            )
            ch = str(bank.ch[rng.choice(cand[:3])])
            used.add(ch)
            picks.append((ch, colour))
            erase(res, g["y0"], g["y1"], g["x0"], g["x1"], m)
        # marks in the line that are not letters (a hyphen, an apostrophe)
        top, bottom = min(g["y0"] for g in r), max(g["y1"] for g in r)
        left, right = r[0]["x0"], r[-1]["x1"]
        for c in components(a):
            if (
                c["kind"] == "ink"
                and h(c) < 0.6 * (bottom - top)
                and top <= c["y0"]
                and c["y1"] <= bottom
                and left <= c["x0"]
                and c["x1"] <= right
            ):
                _, m = pixels(c)
                erase(res, c["y0"], c["y1"], c["x0"], c["x1"], m)
        # lay out: even gaps, word spaces kept; a line wider than the logo's shrinks
        gaps = [r[k + 1]["x0"] - r[k]["x1"] for k in range(len(r) - 1)]
        tight = [gp for gp in gaps if gp <= 0.45 * cap]
        even = (
            max(1, round(float(np.median(tight))))
            if tight
            else max(1, round(0.08 * cap))
        )
        gaps = [gp if gp > 0.45 * cap else even for gp in gaps]
        while True:
            ft = ImageFont.truetype(font_path, size, index=index)
            boxes = [ft.getbbox(ch, anchor="ls") for ch, _ in picks]
            width = sum(b[2] - b[0] for b in boxes) + sum(gaps)
            if width <= (right - left) * 1.02 or size <= 6:
                break
            size = max(6, min(size - 1, int(size * (right - left) / width)))
        x = round((left + right - width) / 2)
        for k, ((ch, colour), b) in enumerate(zip(picks, boxes)):
            draw.text((x - b[0], base), ch, font=ft, fill=colour, anchor="ls")
            x += b[2] - b[0] + (gaps[k] if k < len(gaps) else 0)
        words.append("".join(ch for ch, _ in picks))
    Image.alpha_composite(Image.fromarray(res), layer).save(out)
    return " ".join(words)


def main():
    OUT.mkdir(exist_ok=True)
    names = sys.argv[1:] or sorted(p.stem for p in SRC.glob("*.png"))
    bank = Bank()
    for name in names:
        s = SETTINGS.get(name, {})
        out = OUT / f"{name}.png"
        text = None if s.get("skip") else scramble(SRC / f"{name}.png", out, s, bank)
        if not text:
            out.unlink(missing_ok=True)
        print(name, text or "-")


if __name__ == "__main__":
    main()
