"""Our own country globes, drawn by scripts/render_globes.py."""

import os
import re
import unicodedata

from memi_engine import images

GLOBES_DIR = os.path.join(os.path.dirname(__file__), "static", "img", "globes")


def globe_slug(country):
    """A country's globe filename, without the extension."""
    s = unicodedata.normalize("NFKD", country).encode("ascii", "ignore").decode()
    s = s.lower().replace("(country)", "").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def get_country_globe(country, capital=False):
    """The country on our own globe, with a dot on its capital if asked;
    Wikipedia's map if its globe hasn't been drawn."""
    name = globe_slug(country) + ("-capital" if capital else "")
    if os.path.exists(os.path.join(GLOBES_DIR, name + ".png")):
        return {"name": country, "image": f"/static/img/globes/{name}.png"}
    return images.get_country_shape(country)
