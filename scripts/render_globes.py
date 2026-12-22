"""Draw a globe for every country into memi/static/img/globes/.

Each country is green on a grey world, centred on the globe, with a ring
round it when it is too small to find. Two pictures per country:

    <slug>.png           for the shapes and currencies games
    <slug>-capital.png   the same, with a dot on the capital

Map data: Natural Earth (public domain), fetched by cartopy. Capital
coordinates: Natural Earth's populated places, else the capital's English
Wikipedia article; kept in memi/categories/capital_coords.json, and each one
checked to lie in its country.

Run from the repo root:

    uv run --python 3.13 --with cartopy --with matplotlib --with requests \\
        python scripts/render_globes.py [COUNTRY ...]

Re-run after changing the countries or their capitals. Delete a country from
capital_coords.json to locate its capital again.
"""

import io
import json
import pathlib
import sys
import time
import unicodedata

import cartopy.crs as ccrs
import cartopy.io.shapereader as shp
import matplotlib
import numpy as np
import requests
from PIL import Image

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from memi.categories.countries import ALL, CAPITALS
from memi.globes import globe_slug

OUT_DIR = ROOT / "memi" / "static" / "img" / "globes"
COORDS = ROOT / "memi" / "categories" / "capital_coords.json"

# The game's names that Natural Earth knows otherwise.
ALIAS = {
    "Georgia (country)": "Georgia",
    "Micronesia (country)": "Federated States of Micronesia",
}

PX = 900
OCEAN, LAND, BORDER = "#f6f6f6", "#cfcfcf", "#ffffff"
GREEN, GREEN_EDGE = "#346733", "#1f4a1f"
DOT, DOT_EDGE = "#d7263d", "#ffffff"


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return s.lower().replace("-", " ").replace(".", "").strip()


def parts(g):
    return list(g.geoms) if hasattr(g, "geoms") else [g]


def load_countries():
    by_name = {}
    for r in shp.Reader(
        shp.natural_earth("10m", "cultural", "admin_0_countries")
    ).records():
        for k in ("ADMIN", "NAME", "NAME_LONG", "NAME_EN", "FORMAL_EN", "GEOUNIT"):
            v = r.attributes.get(k)
            if v:
                by_name.setdefault(v, r.geometry)
    return {c: by_name[ALIAS.get(c, c)] for c in ALL}


def wikipedia_coords(session, title):
    for i in range(6):
        r = session.get(
            "https://en.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "titles": title,
                "redirects": 1,
                "prop": "coordinates",
                "format": "json",
            },
            timeout=30,
        )
        if r.text.startswith("{"):
            break
        time.sleep(8 * (i + 1))
    time.sleep(2)
    page = next(iter(r.json()["query"]["pages"].values()))
    co = (page.get("coordinates") or [None])[0]
    return (co["lon"], co["lat"]) if co else None


def locate_capitals(shapes):
    """Each capital's (lon, lat), checked to lie in (or just off) its country."""
    from shapely.geometry import Point

    coords = json.loads(COORDS.read_text()) if COORDS.exists() else {}
    todo = [c for c in ALL if c not in coords]
    if not todo:
        return coords
    places = list(
        shp.Reader(shp.natural_earth("10m", "cultural", "populated_places")).records()
    )
    session = requests.Session()
    session.headers["User-Agent"] = "memi-curation/1.0 (globe render script)"
    for c in todo:
        g, cap = shapes[c], CAPITALS[c]
        name = norm(cap.split(",")[0])
        cands = [
            p.geometry
            for p in places
            if name
            in (norm(p.attributes["NAME"]), norm(p.attributes.get("NAMEASCII") or ""))
            or name in norm(p.attributes.get("NAMEALT") or "").split("|")
        ]
        pt = min(cands, key=g.distance, default=None)
        if pt is None or g.distance(pt) > 0.3:
            for title in (cap, f"{cap}, {c}"):
                found = wikipedia_coords(session, title)
                if found:
                    pt = Point(*found)
                    break
            else:
                raise SystemExit(f"no coordinates for {cap} ({c})")
        if g.distance(pt) > 0.05:
            raise SystemExit(f"{cap} lands {g.distance(pt):.2f}° outside {c}")
        coords[c] = {"lon": round(pt.x, 4), "lat": round(pt.y, 4)}
    COORDS.write_text(
        json.dumps(dict(sorted(coords.items())), ensure_ascii=False, indent=1) + "\n"
    )
    return coords


def unit(p):
    lon, lat = np.radians(p)
    return np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])


def centre(g, cap):
    """The largest piece's middle; for a country spread over an ocean
    (Kiribati), halfway to the capital so that stays in view."""
    big = max(parts(g), key=lambda p: p.area)
    c = (
        big.centroid
        if big.centroid.within(big) or big.area < 50
        else big.representative_point()
    )
    here = (c.x, c.y)
    a, b = unit(here), unit(cap)
    if np.degrees(np.arccos(np.clip(a @ b, -1, 1))) <= 25:
        return here
    m = a + b
    return float(np.degrees(np.arctan2(m[1], m[0]))), float(
        np.degrees(np.arctan2(m[2], np.hypot(m[0], m[1])))
    )


def rings(ax, proj, g, D):
    """A small country gets a ring round each group of its islands, so it
    can be found at all; rings that would overlap become one. A group that
    is under 1% of the country's land (the Netherlands' Caribbean islands)
    gets none."""

    def projected(p):
        xy = proj.transform_points(ccrs.PlateCarree(), *np.array(p.exterior.coords).T)[
            :, :2
        ]
        return xy[np.isfinite(xy).all(axis=1)]

    groups = [(xy, p.area) for p in parts(g) if len(xy := projected(p))]
    if not groups or max(np.ptp(xy, axis=0).max() for xy, _ in groups) / D >= 0.03:
        return

    def ring(pts):
        lo, hi = pts.min(axis=0), pts.max(axis=0)
        return (lo + hi) / 2, max(D * 0.03, np.hypot(*(hi - lo)) / 2 + D * 0.012)

    merged = True
    while merged:
        merged = False
        for i in range(len(groups)):
            for j in range(i + 1, len(groups)):
                (ci, ri), (cj, rj) = ring(groups[i][0]), ring(groups[j][0])
                if np.hypot(*(ci - cj)) < ri + rj:
                    (a, aa), (b, ba) = groups[i], groups.pop(j)
                    groups[i] = (np.vstack([a, b]), aa + ba)
                    merged = True
                    break
            if merged:
                break
    for pts, area in groups:
        if area >= g.area * 0.01:
            c, r = ring(pts)
            ax.add_patch(
                Circle(c, r, fill=False, edgecolor=GREEN, linewidth=2.2, zorder=4)
            )


def render(g, world, cap, dot, path):
    lon, lat = centre(g, cap)
    proj = ccrs.Orthographic(lon, max(-60, min(60, lat)))
    fig = plt.figure(figsize=(PX / 100, PX / 100), dpi=100)
    ax = fig.add_axes([0.01, 0.01, 0.98, 0.98], projection=proj)
    ax.set_global()
    ax.set_facecolor("none")
    ax.spines["geo"].set_edgecolor("#9a9a9a")
    ax.spines["geo"].set_linewidth(1.2)
    x0, x1 = ax.get_xlim()
    ax.add_patch(Circle((0, 0), x1, facecolor=OCEAN, edgecolor="none", zorder=0))
    ax.gridlines(
        color="#b9b9b9",
        linewidth=0.4,
        alpha=0.7,
        xlocs=range(-180, 181, 30),
        ylocs=range(-60, 61, 30),
    )
    ax.add_geometries(
        world,
        ccrs.PlateCarree(),
        facecolor=LAND,
        edgecolor=BORDER,
        linewidth=0.5,
        zorder=2,
    )
    ax.add_geometries(
        [g],
        ccrs.PlateCarree(),
        facecolor=GREEN,
        edgecolor=GREEN_EDGE,
        linewidth=0.6,
        zorder=3,
    )
    rings(ax, proj, g, x1 - x0)
    if dot:
        ax.plot(
            *cap,
            "o",
            transform=ccrs.PlateCarree(),
            markersize=11,
            markerfacecolor=DOT,
            markeredgecolor=DOT_EDGE,
            markeredgewidth=2,
            zorder=5,
        )
    buf = io.BytesIO()
    fig.savefig(buf, format="png", transparent=True)
    plt.close(fig)
    Image.open(buf).quantize(colors=64, method=Image.Quantize.FASTOCTREE).save(
        path, optimize=True
    )


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    shapes = load_countries()
    coords = locate_capitals(shapes)
    world = [
        r.geometry
        for r in shp.Reader(
            shp.natural_earth("50m", "cultural", "admin_0_countries")
        ).records()
    ]
    for c in sys.argv[1:] or ALL:
        cap = (coords[c]["lon"], coords[c]["lat"])
        s = globe_slug(c)
        render(shapes[c], world, cap, False, OUT_DIR / f"{s}.png")
        render(shapes[c], world, cap, True, OUT_DIR / f"{s}-capital.png")
        print(c, flush=True)


if __name__ == "__main__":
    main()
