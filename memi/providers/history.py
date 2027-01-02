"""History providers: events, monuments and people."""

from typing import ClassVar
from urllib.parse import quote

from memi_engine import CategoryProvider, images, register

from memi.categories.events import (
    ALL as EVENT_LIST,
    ARTICLES as EVENT_ARTICLES,
    DIFFICULTY as EVENT_DIFFICULTY,
    ERAS as EVENT_ERAS,
    FILES as EVENT_FILES,
    KINDS as EVENT_KINDS,
    REGIONS as EVENT_REGIONS,
    SUMMARIES as EVENT_SUMMARIES,
    YEARS as EVENT_YEARS,
)
from memi.categories.monuments import (
    ALL as MONUMENT_LIST,
    CONTINENTS as MONUMENT_CONTINENTS,
    DIFFICULTY as MONUMENT_DIFFICULTY,
    LOCATIONS as MONUMENT_LOCATIONS,
)
from memi.categories.people import ALL as PEOPLE_LIST, ROLES as PEOPLE_ROLES
from memi.categories.people_photos import best_known


class EventsProvider(CategoryProvider):
    key = "history:events"
    items = EVENT_LIST
    override_name = True
    filters: ClassVar[dict[str, dict[str, list[str]]]] = {
        "kind": EVENT_KINDS,
        "eras": EVENT_ERAS,
        "regions": EVENT_REGIONS,
        "difficulty": EVENT_DIFFICULTY,
    }
    preview_items: ClassVar[list[str]] = [
        "Moon landing",
        "Storming of the Bastille",
        "Coronation of Napoleon",
        "Sinking of the Titanic",
        "Wright brothers' first flight",
        "Mansa Musa's pilgrimage to Mecca",
    ]

    def get_image(self, item):
        # The hand-picked picture, with the card's "know more" link (and the
        # details panel) on the event's Wikipedia article, not the file page.
        result = images.get_commons_file_image(EVENT_FILES[item])
        if not result:
            return None
        article = EVENT_ARTICLES[item].replace(" ", "_")
        return {
            **result,
            "name": item,
            "url": f"https://en.wikipedia.org/wiki/{quote(article)}",
        }

    def get_tag(self, item):
        return EVENT_YEARS.get(item)

    def get_details(self, item):
        # A summary of our own where the article's opening misses the event.
        if item in EVENT_SUMMARIES:
            return {"text": EVENT_SUMMARIES[item]}
        return super().get_details(item)


class MonumentsProvider(CategoryProvider):
    key = "history:monuments"
    items = MONUMENT_LIST
    map_zoom = 15
    filters: ClassVar[dict[str, dict[str, list[str]]]] = {
        "continents": MONUMENT_CONTINENTS,
        "difficulty": MONUMENT_DIFFICULTY,
    }

    def get_tag(self, item):
        return MONUMENT_LOCATIONS.get(item)


class PeopleProvider(CategoryProvider):
    key = "history:people"
    items = PEOPLE_LIST
    question = "who is it?"
    filters: ClassVar[dict[str, dict[str, list[str]]]] = {
        "roles": PEOPLE_ROLES,
    }

    def get_image(self, item):
        return best_known(item)

    def get_tag(self, item):
        desc = images.get_wikipedia_description(item)
        if desc:
            desc = desc.replace("(born ", "(").replace("(", "").replace(")", "")
            return desc
        return None


register(EventsProvider())
register(MonumentsProvider())
register(PeopleProvider())
