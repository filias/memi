"""Draw the rivers category's maps: the river in blue, country names, no other labels.

Usage, from the repository root:

    uv run --python 3.13 --with cartopy --with matplotlib --with requests \
        python scripts/render_rivers.py [RIVER ...]

Writes memi/static/img/rivers/<slug>.png for every river (or the ones named).

Data:
- The river's course: its OpenStreetMap waterway relation (main stream only),
  found through the river's Wikidata entry (P402), or a few loose ways
  where there is no relation. Ids live in
  memi/categories/river_sources.json, filled in on first sight of a river;
  relations are fetched from the OpenStreetMap API and kept in
  ~/.cache/memi-rivers. Map data © OpenStreetMap contributors, ODbL: the
  rivers category credits it in its footer.
- Land, lakes, borders and country names: Natural Earth (public domain).

A river without an OpenStreetMap relation gets no file, and the game falls
back to a map from its Wikipedia article.
"""

import json
import os
import sys
import time

import cartopy.crs as ccrs
import cartopy.io.shapereader as shp
import matplotlib
import requests
import shapely
from PIL import Image
from shapely.geometry import LineString, box
from shapely.ops import polylabel, unary_union

matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from memi.categories.rivers import ALL
from memi.providers.geography import RIVER_WIKIPEDIA
from memi.rivermaps import RIVERS_DIR, river_slug

SOURCES = os.path.join(
    os.path.dirname(__file__), "..", "memi", "categories", "river_sources.json"
)
CACHE = os.path.expanduser("~/.cache/memi-rivers")
HEADERS = {"User-Agent": "memi-rivers/1.0 (educational game map renderer)"}

SEA = "#cfe3ef"
LAND = "#f4ecd8"
BORDER = "#b9ab8c"
LABEL = "#7d705a"
RIVER = "#1f6fd1"
SIZE = 900

# Stretches that a river's usual course includes, but that OpenStreetMap
# keeps as rivers of their own (English Wikipedia titles): headwaters, and
# the lower course to the sea where it takes another name.
WITH = {
    "Nile": ["White Nile", "Blue Nile"],
    "Volta River": ["Black Volta"],
    "Yangtze": ["Jinsha River"],
    "Congo River": ["Lualaba River"],
    "Paraná River": ["Paranaíba River", "Paraná de las Palmas", "Paraná Guazú"],
    "Amazon River": ["Ucayali River"],
    "Ganges": ["Padma River", "Lower Meghna"],
    "Tigris": ["Shatt al-Arab"],
    "Euphrates": ["Shatt al-Arab"],
}
# Deltas whose branches are the river's own side streams: those inside
# (lon0, lat0, lon1, lat1) are drawn, so the river reaches the sea.
DELTA_BRANCHES = {"Nile": (29.5, 30.0, 32.7, 31.7)}
# A delta: its river with every channel, inside (lon0, lat0, lon1, lat1).
DELTAS = {"Danube Delta": ("Danube", (28.15, 44.75, 29.75, 45.5))}
# Rivers whose OpenStreetMap course is too broken to draw.
SKIP = {"Pearl River (China)"}  # its main stem, the Xi, comes out in pieces
# Shorter country names where Natural Earth's are long for a small map.
SHORT = {"United States of America": "United States"}


def _get(url, **params):
    for attempt in range(4):
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=120)
            if r.status_code == 200:
                return r.json()
        except (requests.RequestException, ValueError):
            pass
        time.sleep(5 * (attempt + 1))
    sys.exit(f"Could not fetch {url} {params}")


def resolve(sources, river):
    """The river's Wikidata and OpenStreetMap ids, looked up once and kept."""
    if river in sources:
        return sources[river]
    title = RIVER_WIKIPEDIA.get(river, river)
    q = _get(
        "https://en.wikipedia.org/w/api.php",
        action="query",
        format="json",
        prop="pageprops",
        ppprop="wikibase_item",
        redirects=1,
        titles=title,
    )["query"]
    page = next(iter(q["pages"].values()))
    qid = page.get("pageprops", {}).get("wikibase_item")
    osm = None
    if qid:
        claims = _get(
            "https://www.wikidata.org/w/api.php",
            action="wbgetentities",
            ids=qid,
            props="claims",
            format="json",
        )["entities"][qid].get("claims", {})
        if claims.get("P402"):
            osm = int(claims["P402"][0]["mainsnak"]["datavalue"]["value"])
    sources[river] = {"wikidata": qid, "osm": osm}
    print(f"  {river}: {qid}, relation {osm}")
    return sources[river]


def fetch(kind, oid):
    """A relation or way with its members' geometry, from the cache or the OSM API."""
    name = f"{oid}.json" if kind == "relation" else f"way-{oid}.json"
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        d = _get(f"https://api.openstreetmap.org/api/0.6/{kind}/{oid}/full.json")
        nodes = {e["id"]: e for e in d["elements"] if e["type"] == "node"}
        ways = {e["id"]: e for e in d["elements"] if e["type"] == "way"}

        def geometry(way):
            return [
                {"lon": nodes[n]["lon"], "lat": nodes[n]["lat"]}
                for n in way["nodes"]
                if n in nodes
            ]

        if kind == "way":
            main = dict(ways[oid], geometry=geometry(ways[oid]))
        else:
            main = next(
                e for e in d["elements"] if e["type"] == "relation" and e["id"] == oid
            )
            for m in main.get("members", []):
                if m["type"] == "way" and m["ref"] in ways:
                    m["geometry"] = geometry(ways[m["ref"]])
        os.makedirs(CACHE, exist_ok=True)
        with open(path, "w") as f:
            json.dump({"elements": [main]}, f)
        time.sleep(1.5)
    with open(path) as f:
        elements = json.load(f)["elements"]
    if kind == "way":
        return elements[0]
    return next(
        e
        for e in elements
        if e["type"] == "relation" and e.get("tags", {}).get("type") == "waterway"
    )


def course(sources, river):
    if river in DELTAS:
        parent, bbox = DELTAS[river]
        lines = stream(sources, parent, side=True)
        return lines.intersection(box(*bbox)) if lines is not None else None
    parts = [stream(sources, r) for r in [river, *WITH.get(river, [])]]
    if parts[0] is None:
        return None
    if river in DELTA_BRANCHES:
        branches = stream(sources, river, side=True)
        parts.append(branches.intersection(box(*DELTA_BRANCHES[river])))
    return unary_union([p for p in parts if p is not None])


def stream(sources, river, side=False):
    """The river's main stream (with side channels when asked) as lines: its
    relation's, or a few loose ways where OpenStreetMap has no relation."""
    src = resolve(sources, river)
    roles = {"main_stream", "", None} | ({"side_stream"} if side else set())
    lines = []
    if src.get("osm"):
        for m in fetch("relation", src["osm"]).get("members", []):
            if m["type"] == "way" and m.get("role") in roles and m.get("geometry"):
                lines.append([(p["lon"], p["lat"]) for p in m["geometry"] if p])
    for wid in src.get("osm_ways", []):
        lines.append([(p["lon"], p["lat"]) for p in fetch("way", wid)["geometry"]])
    lines = [LineString(pts) for pts in lines if len(pts) > 1]
    return unary_union(lines) if lines else None


def to_proj(proj, g):
    pc = ccrs.PlateCarree()
    return shapely.transform(
        g, lambda c: proj.transform_points(pc, c[:, 0], c[:, 1])[:, :2]
    )


def load_world():
    countries = shp.Reader(
        shp.natural_earth("10m", "cultural", "admin_0_countries")
    ).records()
    # The United Kingdom as its four nations: rivers say "England", "Wales".
    units = [
        (c.attributes["NAME"], c.geometry)
        for c in countries
        if c.attributes["ADM0_A3"] != "GBR"
    ]
    for u in shp.Reader(
        shp.natural_earth("10m", "cultural", "admin_0_map_units")
    ).records():
        if u.attributes["ADM0_A3"] == "GBR":
            units.append((u.attributes["NAME"], u.geometry))
    lakes = list(shp.Reader(shp.natural_earth("10m", "physical", "lakes")).geometries())
    return units, lakes


def render(river, geom, units, lakes, out):
    c = geom.centroid
    proj = ccrs.LambertAzimuthalEqualArea(central_longitude=c.x, central_latitude=c.y)
    pc = ccrs.PlateCarree()
    pgeom = to_proj(proj, geom)
    x0, y0, x1, y1 = pgeom.bounds
    # Square, a little wider than the river, and never under 700 km across so
    # a small river keeps enough coast and borders around it to be placed.
    span = max(max(x1 - x0, y1 - y0) * 1.3, 250_000 if river in DELTAS else 700_000)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ext = (cx - span / 2, cx + span / 2, cy - span / 2, cy + span / 2)
    view = box(ext[0], ext[2], ext[1], ext[3])
    per_px = span / SIZE

    # Only what is near the river, so the far side of the Earth never projects.
    gx0, gy0, gx1, gy1 = geom.bounds
    pad = max(15, gx1 - gx0, gy1 - gy0)
    region = box(gx0 - pad, max(gy0 - pad, -85), gx1 + pad, min(gy1 + pad, 85))
    near = []
    for name, g in units:
        if g.intersects(region):
            g = g.buffer(0).intersection(region)
            if not g.is_empty:
                near.append((SHORT.get(name, name), g, to_proj(proj, g)))
    near_lakes = [
        lk.buffer(0).intersection(region) for lk in lakes if lk.intersects(region)
    ]

    fig = plt.figure(figsize=(SIZE / 100, SIZE / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1], projection=proj)
    ax.set_extent(ext, crs=proj)
    ax.set_facecolor(SEA)
    ax.spines["geo"].set_visible(False)
    ax.add_geometries(
        [g for _, g, _ in near], pc, facecolor=LAND, edgecolor=BORDER, linewidth=0.9
    )
    ax.add_geometries(near_lakes, pc, facecolor=SEA, edgecolor="none")
    for colour, width in (("white", 6.5), (RIVER, 3.4)):
        ax.add_geometries(
            [geom],
            pc,
            facecolor="none",
            edgecolor=colour,
            linewidth=width,
            capstyle="round",
            joinstyle="round",
        )

    # Country names on the visible part of each country, kept off the river
    # and off each other, the biggest countries first.
    inner = view.buffer(-span * 0.04)
    river_zone = pgeom.buffer(per_px * 10)
    river_edge = pgeom.buffer(per_px * 4)
    visible = []
    for name, _, pg in near:
        vis = pg.buffer(0).intersection(inner)
        if vis.area > 0.012 * span * span:
            visible.append((vis.area, name, vis))
    placed = []
    for area, name, vis in sorted(visible, key=lambda t: -t[0]):
        fs = min(18, 11 + 9 * (area / (span * span)) ** 0.5)
        w = len(name) * fs * 0.62 * per_px
        h = fs * 1.5 * per_px
        free = vis.difference(river_zone)
        parts = [
            q
            for q in getattr(free, "geoms", [free])
            if q.geom_type == "Polygon" and not q.is_empty
        ]
        for q in sorted(parts, key=lambda q: -q.area):
            pt = polylabel(q, tolerance=per_px * 2)
            lab = box(pt.x - w / 2, pt.y - h / 2, pt.x + w / 2, pt.y + h / 2)
            if (
                lab.within(view)
                and not lab.intersects(river_edge)
                and not any(lab.intersects(o) for o in placed)
            ):
                placed.append(lab)
                ax.text(
                    pt.x,
                    pt.y,
                    name,
                    transform=proj,
                    ha="center",
                    va="center",
                    fontsize=fs,
                    color=LABEL,
                    zorder=5,
                )
                break
    tmp = out + ".tmp.png"
    fig.savefig(tmp, dpi=100)
    plt.close(fig)
    # A small palette keeps each map near 50 KB.
    Image.open(tmp).convert("RGB").quantize(64).save(out, optimize=True)
    os.remove(tmp)


def main():
    with open(SOURCES) as f:
        sources = json.load(f)
    units, lakes = load_world()
    os.makedirs(RIVERS_DIR, exist_ok=True)
    missing = []
    try:
        for river in sys.argv[1:] or ALL:
            if river in SKIP:
                continue
            geom = course(sources, river)
            if geom is None or geom.is_empty:
                missing.append(river)
                continue
            render(
                river,
                geom,
                units,
                lakes,
                os.path.join(RIVERS_DIR, river_slug(river) + ".png"),
            )
            print("drew", river)
    finally:
        with open(SOURCES, "w") as f:
            json.dump(dict(sorted(sources.items())), f, indent=1, ensure_ascii=False)
            f.write("\n")
    if missing:
        print("No OpenStreetMap course, left to Wikipedia:", ", ".join(missing))


if __name__ == "__main__":
    main()
