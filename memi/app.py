"""Memi - the global memory card game instance.

This is the entry point that creates the Flask app using memi-engine.
All category-specific logic lives in memi/providers/.
"""

import os
from html import escape

import requests as http_requests
from flask import Response, redirect
from memi_engine import MemiConfig, create_app
from memi_engine.images import BONES_API_URL

# Import providers — this registers them in the engine
import memi.providers  # noqa: F401
from memi.categories.events import CREDITED as EVENT_CREDITS
from memi.descriptions import DESCRIPTIONS

# The about page's credits for the historical-events pictures whose licence
# asks for one (the rest are public domain).
EVENT_CREDITS_HTML = (
    "<h2>Picture credits</h2>"
    "<p>The pictures come from Wikipedia and Wikimedia Commons. These, in"
    " historical events, ask for a credit:</p><ul>"
    + "".join(
        f'<li>{escape(name)}: <a href="{escape(url)}">{escape(author)}</a>, {escape(lic)}</li>'
        for name, (author, lic, url) in EVENT_CREDITS.items()
    )
    + "</ul>"
)

# The home card: "pick a category" above a hand of five cards dealt on the
# world map, shuffled every few seconds: the engine's deck (static/js/deck.js),
# from WORLD_DECK below, which memi.games shows too. static/map-world.png: the
# outline of Wikimedia Commons' "Flag-map of the world Inkscape.png" (public
# domain), in one colour.
HOME_CARD_HTML = """
<style>
    #status.home { width: 100%; text-align: center; }
    #status .memi-deck { margin-bottom: 1rem; }
    #done-art .home-map { display: block; max-width: 80%; max-height: calc(min(500px, 90vw) * 0.6); margin: 0 auto 1.5rem; }
</style>
<script src="/static/js/deck.js"></script>
<script>
(function () {
    var status = document.getElementById('status');
    if (status && status.textContent.trim() === 'pick a category') {
        status.classList.add('home');
        status.insertAdjacentHTML('afterbegin', '<div class="memi-deck" data-map="/static/map-world.png" data-color="#0d9488" data-fill="#card"></div>');
        window.memiDeck();
    }
})();
</script>
"""

# World's cover cards, at /api/deck: pictures of its own (static/deck/), all
# public domain or CC0, each cut so its subject sits where a card shows it:
# clear of the badge (top left), the seal (top) and the right third, which
# the next card covers. A hand always holds a woman ("w"), and the red panda
# more often than not ("f").
WORLD_DECK = [
    {"category": "history:people", "item": "Rosa Parks", "img": "/static/deck/parks.jpg", "w": 1},
    {"category": "history:people", "item": "Mahatma Gandhi", "img": "/static/deck/gandhi.jpg"},
    {"category": "history:people", "item": "Frida Kahlo", "img": "/static/deck/frida.jpg", "w": 1},
    {"category": "history:people", "item": "Marie Curie", "img": "/static/deck/curie.jpg", "w": 1},
    {"category": "history:people", "item": "Amelia Earhart", "img": "/static/deck/earhart.jpg", "w": 1},
    {"category": "history:people", "item": "Albert Einstein", "img": "/static/deck/einstein.jpg"},
    {"category": "culture:art:paintings", "item": "Girl with a Pearl Earring",
     "img": "/static/deck/pearl.jpg", "w": 1},
    {"category": "culture:art:paintings", "item": "Mona Lisa", "img": "/static/deck/monalisa.jpg", "w": 1},
    {"category": "culture:art:paintings", "item": "The Starry Night", "img": "/static/deck/starry.jpg"},
    {"category": "culture:art:paintings", "item": "The Great Wave off Kanagawa",
     "img": "/static/deck/wave.jpg"},
    {"category": "history:monuments", "item": "Eiffel Tower", "img": "/static/deck/eiffel.jpg"},
    {"category": "history:monuments", "item": "Great Sphinx of Giza", "img": "/static/deck/sphinx.jpg"},
    {"category": "history:monuments", "item": "Statue of Liberty", "img": "/static/deck/liberty.jpg"},
    {"category": "nature:animals", "item": "Red panda", "img": "/static/deck/redpanda.jpg", "f": 1},
    {"category": "nature:animals", "item": "Snow leopard", "img": "/static/deck/snowleopard.jpg"},
    {"category": "nature:space:solar system", "item": "Saturn", "img": "/static/deck/saturn.jpg"},
    {"category": "nature:space:solar system", "item": "Earth", "img": "/static/deck/earth.jpg"},
    {"category": "history:events", "item": "Moon landing", "img": "/static/deck/moon.jpg"},
    {"category": "nature:landscapes", "item": "Moraine Lake", "img": "/static/deck/moraine.jpg"},
]

config = MemiConfig(
    deck=WORLD_DECK,
    done_html='<img class="home-map" src="/static/map-world.png" alt="World">',
    # Details panel beside the card on reveal: the Wikipedia intro and, for
    # monuments and landscapes, a map.
    layout="enriched",
    title="memi world",
    subtitle="practise your memory",
    # Search and link previews (see memi_engine/seo.py): what Google shows
    # for the home page and for each category's landing page.
    description="Free picture quiz to train your memory: name animals, flags, capitals, paintings, monuments, historical events and film characters. No account needed.",
    home_title="memi world — free picture quiz: animals, flags, art and more",
    category_title="{category} picture quiz — {title}",
    category_description="{category}: {count} cards to name from memory. {description}",
    category_intro="{count} cards in this category. Look at each picture and try to answer before you reveal it.",
    category_descriptions=DESCRIPTIONS,
    # IndexNow (Bing and others): public by design, served at /<key>.txt.
    indexnow_key="1b0213ab077d4c96906655385846cb2a",
    filter_title="{category} picture quiz: {option} — {title}",
    filter_description="{category}, {option} only: {count} cards to name from memory. Free picture quiz, no account needed.",
    favicon_color="#0d9488",
    # The home page's link preview (static/og.jpg, drawn by
    # scripts/render_og.py): five of the home card's cards dealt on the map,
    # drawn like a shared card. A link preview can't shuffle, so it keeps one
    # hand. Category pages still draw their own from their pictures.
    og_image="https://world.memi.games/static/og.jpg",
    # "events" alone says little in a menu or a search result; the page stays
    # at /events.
    category_labels={"events": "historical events"},
    # How a shared card names its category where the automatic name (the
    # category with the one it sits in, "countries › shapes") reads backwards
    # or says nothing more.
    card_category_names={
        "culture:cinema:characters:star wars": "star wars characters",
        "culture:cinema:characters:lord of the rings": "lord of the rings characters",
        "culture:cinema:characters:harry potter": "harry potter characters",
        "culture:cinema:characters:disney": "disney characters",
        "culture:cinema:characters:marvel": "marvel characters",
        "culture:cinema:characters:dc": "dc characters",
        "culture:cinema:movies:posters": "movie posters",
        "culture:cinema:movies:scenes": "movie scenes",
        "culture:cinema:tv shows:scenes": "tv show scenes",
        "culture:sports:olympics:summer": "summer olympics",
        "culture:sports:olympics:winter": "winter olympics",
        "culture:sports:fifa world cup": "fifa world cup",
        "culture:sports:uefa euro": "uefa euro",
        "history:events": "historical events",
        "nature:plants:other": "plants",
        "nature:space:deep space": "deep space",
    },
    sponsor_url="https://github.com/sponsors/filias",
    sponsor_text="sponsor",
    # The memi.games landing page, then every other public edition (memi
    # mallorca is private), in the landing page's order.
    related_sites=[
        {"name": "memi.games", "url": "https://memi.games"},
        {"name": "memi portugal", "url": "https://pt.memi.games"},
        {"name": "memi lisboa", "url": "https://lx.memi.games"},
        {"name": "memi slovensko", "url": "https://sk.memi.games"},
        {"name": "memi united states", "url": "https://us.memi.games"},
        {"name": "memi pyrenees", "url": "https://py.memi.games"},
        {"name": "memi kraków", "url": "https://kr.memi.games"},
        {"name": "memi romania", "url": "https://ro.memi.games"},
    ],
    about_html="""
        <p>I love games and I've always wanted a simple card game that would
        help me learn new things while keeping my memory sharp.</p>
        <p>Memi is that game. Countries, movies, animals, paintings, famous
        people &mdash; there's always something new to learn or remember.</p>

        <h2>How to play</h2>
        <p>Pick a category, look at the picture and try to name it before revealing
        the answer. No accounts, no scores, no time limits &mdash; just you and your
        memory.</p>
        <ul>
            <li><strong>To learn:</strong> when you don't know one, reveal the answer
            and read about it &mdash; each time strengthens the link between the
            picture and the name.</li>
            <li><strong>To test yourself:</strong> once a category feels familiar, go
            through it and see how many you can name without revealing.</li>
        </ul>

        <h2>Play with your friends</h2>
        <p>Memi is more fun with someone else. Every card has a share button right
        next to its question:</p>
        <ul>
            <li><strong>ask a friend:</strong> sends the card without its answer.
            Your friend sees the picture and the question and has to name it before
            revealing it &mdash; send the one that stumped you, or one you bet
            they'll get wrong.</li>
            <li><strong>share the answer:</strong> once revealed, sends the card
            with its answer, to pass on something you've just learned.</li>
        </ul>
        <p>The link opens straight on that card, with its picture as the preview in
        WhatsApp, Signal, Slack and the like, and nobody needs an account. The
        address bar always holds a link to the category you're playing, too, so you
        can send a whole category.</p>
        <p>Some ideas: send someone a card a day, get ready for a trip together with
        the cards of the place you're going to, or play a category at the table,
        taking turns.</p>

        <h2>More features</h2>
        <ul>
            <li><strong>clues:</strong> shows the answer's first letter, then the
            next, and so on &mdash; for when the name is on the tip of your
            tongue.</li>
            <li><strong>on reveal:</strong> a short summary sits beside the card
            (below it on phones), with a map for some places; <em>know more</em>
            opens the whole Wikipedia article.</li>
            <li><strong>report:</strong> flags a card whose picture doesn't match its
            answer (a wrong or broken picture), so it gets fixed.</li>
        </ul>

        <h2>Why it works</h2>
        <p>This is a simple form of <em>active recall</em> &mdash; pulling
        information out of memory instead of re-reading it. The <em>testing
        effect</em>, well documented in cognitive psychology, shows that retrieval
        practice builds more durable memory traces than re-exposure alone.</p>
        <p>Because each prompt is a picture, the game also leverages the
        <em>picture superiority effect</em>: images are encoded more richly than
        words and are easier to retrieve later. Naming the item is a form of
        <em>cued recall</em>, sitting between simple recognition (&ldquo;have I seen
        this before?&rdquo;) and unaided <em>free recall</em>.</p>
        <p>Short, frequent sessions outperform long ones &mdash; the <em>spacing
        effect</em>. A few minutes a day is enough.</p>
    """ + EVENT_CREDITS_HTML,
    analytics_html=(
        '<script data-goatcounter="https://memi.goatcounter.com/count"'
        ' async src="//gc.zgo.at/count.js"></script>'
    ) + HOME_CARD_HTML,
    footers={
        "osm": (
            'River maps from <a href="https://www.openstreetmap.org/copyright"'
            ' target="_blank" rel="noopener"'
            ' style="color:var(--tag-secondary);">© OpenStreetMap contributors</a>'
            " and Natural Earth"
        ),
        "tmdb": (
            '<a href="https://www.themoviedb.org/" target="_blank" rel="noopener"'
            ' style="opacity:0.4;"><img src="/static/tmdb-logo.svg" alt="TMDB"'
            ' style="height:1rem;"></a>'
        ),
        "eskeletons": (
            'Bone images courtesy of <a href="https://www.eskeletons.org/"'
            ' target="_blank" rel="noopener"'
            ' style="color:var(--tag-secondary);">eSkeletons.org</a>,'
            " John Kappelman &amp; UT Austin"
            ' (<a href="https://creativecommons.org/licenses/by-nc-sa/4.0/"'
            ' target="_blank" rel="noopener"'
            ' style="color:var(--tag-secondary);">CC BY-NC-SA 4.0</a>)'
        ),
        "musicbrainz": (
            'Album covers from <a href="https://coverartarchive.org/"'
            ' target="_blank" rel="noopener"'
            ' style="color:var(--tag-secondary);">Cover Art Archive</a>'
            ' / <a href="https://musicbrainz.org/" target="_blank"'
            ' rel="noopener" style="color:var(--tag-secondary);">MusicBrainz</a>'
        ),
    },
)

# Create the app with instance static folder for logos etc.
instance_static = os.path.join(os.path.dirname(__file__), "static")
app = create_app(config, instance_static=instance_static)

# The "all" categories are gone: a group is played one category at a time.
# Their addresses, shared or indexed, go to the nearest category for good.
MOVED_CATEGORIES = {
    "culture-brands-all": "tech",
    "culture-cinema-characters-all": "star-wars",
    "culture-sports-olympics-all": "summer",
    "nature-all": "animals",
    "nature-plants-all": "flowers",
    "nature-space-all": "solar-system",
}
for _old, _new in MOVED_CATEGORIES.items():
    app.add_url_rule(
        f"/{_old}", f"moved_{_old}", lambda new=_new: redirect(f"/{new}", 301)
    )


# Bones image proxy (specific to this instance)
@app.route("/api/bones/image/<bone_id>")
def bones_image(bone_id):
    """Proxy bone images from the Bones API."""
    try:
        resp = http_requests.get(f"{BONES_API_URL}/bones/{bone_id}", timeout=10)
        if resp.status_code != 200:
            return "Not found", 404
        data = resp.json()
        image_path = data.get("image")
        if not image_path:
            return "Not found", 404
        img_resp = http_requests.get(f"{BONES_API_URL}{image_path}", timeout=10)
        if img_resp.status_code != 200:
            return "Not found", 404
        return Response(
            img_resp.content,
            content_type=img_resp.headers.get("content-type", "image/jpeg"),
        )
    # The only things that can fail here are the two HTTP calls and the JSON
    # decode; anything else is a real bug and should surface as a 500.
    except (http_requests.RequestException, ValueError):
        return "Not found", 404


# Categories that moved group: the "humans" group is gone (bones to
# science, people to history), monuments went to history, and art lost its
# "paintings" level. Their short addresses never changed, but the long ones
# that earlier versions shared did; send those on.
MOVED = {
    "humans-bones": "bones",
    "humans-people": "people",
    "culture-art-monuments": "monuments",
    "culture-art-paintings-movements": "movements",
    "culture-art-paintings-painters": "painters",
    "culture-art-paintings-paintings": "paintings",
}


def moved_category(old):
    return redirect(f"/{MOVED[old]}", code=301)


for _old in MOVED:
    app.add_url_rule(
        f"/{_old}", f"moved-{_old}", moved_category, defaults={"old": _old}
    )
