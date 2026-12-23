"""Our own river maps, drawn by scripts/render_rivers.py."""

import os
import re
import unicodedata

from memi_engine import images

RIVERS_DIR = os.path.join(os.path.dirname(__file__), "static", "img", "rivers")


def river_slug(river):
    s = unicodedata.normalize("NFKD", river).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def get_river_map(river, wikipedia_title=None):
    """Our map of the river when there is one, else a map from its article."""
    name = river_slug(river)
    if os.path.exists(os.path.join(RIVERS_DIR, name + ".png")):
        return {"name": river, "image": f"/static/img/rivers/{name}.png"}
    return images.get_river_map(wikipedia_title or river)
