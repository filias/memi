"""Culture providers: paintings, characters, cinema, music, sports, brands."""

import pathlib
from typing import ClassVar
from urllib.parse import quote

from memi_engine import CategoryProvider, images, register

from memi import tmdb_info
from memi.categories.albums import (
    ALL as ALBUM_LIST,
    ARTISTS as ALBUM_ARTISTS,
    MBIDS as ALBUM_MBIDS,
    YEARS as ALBUM_YEARS,
)
from memi.categories.brands import (
    AIRLINES_NAMES,
    AUTOMOTIVE_NAMES,
    BRAND_TAGS,
    FASHION_NAMES,
    FOOD_AND_DRINK_NAMES,
    TECH_NAMES,
)
from memi.categories.characters import (
    ANIME,
    DC,
    DISNEY,
    HARRY_POTTER,
    LORD_OF_THE_RINGS,
    MARVEL,
    STAR_WARS,
)
from memi.categories.directors import ALL as DIRECTOR_LIST
from memi.categories.instruments import (
    ALL as INSTRUMENT_LIST,
    FAMILIES as INSTRUMENT_FAMILIES,
)
from memi.categories.logos import LOGOS
from memi.categories.movies import ALL as MOVIE_LIST, YEARS as MOVIE_YEARS
from memi.categories.paintings import (
    MOVEMENT_PERIODS,
    MOVEMENTS,
    PAINTERS,
    PAINTING_INFO,
    PAINTINGS,
)
from memi.categories.people import ACTORS
from memi.categories.people_photos import best_known
from memi.categories.sports import (
    EUROS_ALL,
    FOOTBALL_CLUBS_ALL,
    IMAGE_FILES as SPORT_IMAGE_FILES,
    SPORTS_ALL,
    SUMMER_OLYMPICS_ALL,
    TAGS as SPORT_TAGS,
    WIKIPEDIA as SPORT_WIKIPEDIA,
    WINTER_OLYMPICS_ALL,
    WORLD_CUPS_ALL,
)
from memi.categories.tvshows import ALL as TV_LIST, YEARS as TV_YEARS

# -- Paintings --

class PaintingMovementsProvider(CategoryProvider):
    key = "culture:art:movements"
    items = MOVEMENTS

    def get_tag(self, item):
        return MOVEMENT_PERIODS.get(item)


class PaintersProvider(CategoryProvider):
    key = "culture:art:painters"
    items = PAINTERS
    question = "who is it?"


class PaintingsProvider(CategoryProvider):
    key = "culture:art:paintings"
    items = PAINTINGS

    def get_tag(self, item):
        return PAINTING_INFO.get(item)


# -- Characters --

FANDOM_WIKIS = {
    "culture:cinema:characters:star wars": "starwars",
    "culture:cinema:characters:lord of the rings": "lotr",
    "culture:cinema:characters:harry potter": "harrypotter",
    "culture:cinema:characters:disney": "disney",
    "culture:cinema:characters:marvel": "marvel",
    "culture:cinema:characters:dc": "dc",
    "culture:cinema:characters:anime": None,
}


def _make_character_provider(key, item_list):
    wiki = FANDOM_WIKIS.get(key)

    class CharProvider(CategoryProvider):
        question = "who is it?"

    CharProvider.key = key
    CharProvider.items = item_list

    if wiki:
        def get_image(self, item):
            result = images.get_fandom_image(item, wiki)
            if result and result.get("image"):
                # Fandom gives only a picture: link the character's Wikipedia
                # article, so "know more" and the details panel have one.
                slug = quote(item.replace(" ", "_"))
                return {**result, "url": f"https://en.wikipedia.org/wiki/{slug}"}
            return images.get_wikipedia_image(item)
        CharProvider.get_image = get_image
    else:
        # Anime: no fandom wiki, just wikipedia
        pass

    return CharProvider


CharStarWarsProvider = _make_character_provider("culture:cinema:characters:star wars", STAR_WARS)
CharLotrProvider = _make_character_provider("culture:cinema:characters:lord of the rings", LORD_OF_THE_RINGS)
CharHPProvider = _make_character_provider("culture:cinema:characters:harry potter", HARRY_POTTER)
CharDisneyProvider = _make_character_provider("culture:cinema:characters:disney", DISNEY)
CharMarvelProvider = _make_character_provider("culture:cinema:characters:marvel", MARVEL)
CharDCProvider = _make_character_provider("culture:cinema:characters:dc", DC)
CharAnimeProvider = _make_character_provider("culture:cinema:characters:anime", ANIME)


# -- Actors & Directors --

class ActorsProvider(CategoryProvider):
    key = "culture:cinema:actors"
    items = ACTORS
    question = "who is it?"

    def get_image(self, item):
        return best_known(item)

    def get_tag(self, item):
        desc = images.get_wikipedia_description(item)
        if desc:
            desc = desc.replace("(born ", "(").replace("(", "").replace(")", "")
            return desc
        return None


class DirectorsProvider(CategoryProvider):
    key = "culture:cinema:directors"
    items = DIRECTOR_LIST
    question = "who is it?"

    def get_tag(self, item):
        desc = images.get_wikipedia_description(item)
        if desc:
            desc = desc.replace("(born ", "(").replace("(", "").replace(")", "")
            return desc
        return None


# -- Movies --

class ScreenDetails:
    """Films and shows: TMDB's synopsis in the details panel, and "know more"
    on the Wikipedia article the item is named after. Without a synopsis the
    panel falls back to that article's opening."""

    tmdb_kind = "movie"
    tmdb_picture = "poster"
    years: ClassVar[dict[str, str]] = {}

    def get_image(self, item):
        result = tmdb_info.image(
            item, self.tmdb_kind, self.years.get(item), self.tmdb_picture
        ) or images.get_wikipedia_image(item)
        if not result:
            return None
        url = "https://en.wikipedia.org/wiki/" + quote(item.replace(" ", "_"))
        return {**result, "url": result.get("url") or url}

    def get_details(self, item):
        text = tmdb_info.overview(item, self.tmdb_kind, self.years.get(item))
        if text:
            return {"text": text}
        return super().get_details(item)


class MoviePostersProvider(ScreenDetails, CategoryProvider):
    """A poster nearly always carries the film's title, so the card asks for
    the year instead: the year is the answer, the title its tag."""

    key = "culture:cinema:movies:posters"
    items = MOVIE_LIST
    years = MOVIE_YEARS
    footers: ClassVar[list[str]] = ["tmdb"]
    question = "which year?"
    tag_style = "plain"  # a title, even one ending in digits ("Blade Runner 2049")

    def get_image(self, item):
        result = super().get_image(item)
        year = MOVIE_YEARS.get(item)
        if not result or not year:
            return None
        return {**result, "name": year}

    def get_tag(self, item):
        return item.split(" (")[0]


class MovieScenesProvider(ScreenDetails, CategoryProvider):
    key = "culture:cinema:movies:scenes"
    tmdb_picture = "backdrop"
    items = MOVIE_LIST
    years = MOVIE_YEARS
    footers: ClassVar[list[str]] = ["tmdb"]

    def get_tag(self, item):
        return MOVIE_YEARS.get(item)


# -- TV Shows --

class TVShowsProvider(ScreenDetails, CategoryProvider):
    key = "culture:cinema:tv shows:scenes"
    tmdb_kind = "tv"
    tmdb_picture = "backdrop"
    items = TV_LIST
    years = TV_YEARS
    footers: ClassVar[list[str]] = ["tmdb"]

    def get_tag(self, item):
        return TV_YEARS.get(item)


# -- Albums --

class AlbumsProvider(CategoryProvider):
    key = "culture:music:albums"
    items = ALBUM_LIST
    footers: ClassVar[list[str]] = ["musicbrainz"]

    def get_image(self, item):
        mbid = ALBUM_MBIDS.get(item)
        return images.get_album_cover(item, mbid)

    def get_tag(self, item):
        artist = ALBUM_ARTISTS.get(item)
        year = ALBUM_YEARS.get(item, "")
        if artist:
            return f"{artist} {year}"
        return None


# -- Instruments --

class InstrumentsProvider(CategoryProvider):
    key = "culture:music:instruments"
    items = INSTRUMENT_LIST
    filters: ClassVar[dict[str, dict[str, list[str]]]] = {
        "families": INSTRUMENT_FAMILIES,
    }


# -- Sports --

def _make_sports_provider(key, item_list):
    class SportsProvider(CategoryProvider):
        light_bg = True
        override_name = True

        def get_image(self, item):
            if item in LOGOS:
                return {"name": item, "image": LOGOS[item]}
            image_file = SPORT_IMAGE_FILES.get(item)
            if image_file:
                result = images.get_wikipedia_file_image(image_file)
                if result and result.get("image"):
                    return result
            wiki = SPORT_WIKIPEDIA.get(item, item)
            return images.get_wikipedia_image(wiki)

        def get_tag(self, item):
            return SPORT_TAGS.get(item)

    SportsProvider.key = key
    SportsProvider.items = item_list
    return SportsProvider


SportsAllProvider = _make_sports_provider("culture:sports:sports", SPORTS_ALL)
SummerOlympicsProvider = _make_sports_provider("culture:sports:olympics:summer", SUMMER_OLYMPICS_ALL)
WinterOlympicsProvider = _make_sports_provider("culture:sports:olympics:winter", WINTER_OLYMPICS_ALL)
WorldCupsProvider = _make_sports_provider("culture:sports:fifa world cup", WORLD_CUPS_ALL)
EurosProvider = _make_sports_provider("culture:sports:uefa euro", EUROS_ALL)
FootballClubsProvider = _make_sports_provider("culture:sports:football clubs", FOOTBALL_CLUBS_ALL)


# -- Brands --

# Logos with their letters shuffled (scripts/scramble_logos.py): the card shows
# that one, and the reveal the real logo. A logo with no letters to shuffle has
# no scrambled copy, and its card shows the real logo.
SCRAMBLED = {
    p.name
    for p in (pathlib.Path(__file__).parent.parent / "static" / "logos" / "brands_scrambled").glob("*.png")
}


def _make_brands_provider(key, item_list):
    class BrandsProvider(CategoryProvider):
        light_bg = True
        override_name = True

        def get_image(self, item):
            if item not in LOGOS:
                return None
            logo = LOGOS[item]
            name = logo.rsplit("/", 1)[-1]
            if logo.startswith("/static/logos/brands/") and name in SCRAMBLED:
                return {"name": item, "image": f"/static/logos/brands_scrambled/{name}", "reveal_image": logo}
            return {"name": item, "image": logo}

        def get_tag(self, item):
            return BRAND_TAGS.get(item)

    BrandsProvider.key = key
    BrandsProvider.items = item_list
    return BrandsProvider


BrandsTechProvider = _make_brands_provider("culture:brands:tech", TECH_NAMES)
BrandsAutoProvider = _make_brands_provider("culture:brands:automotive", AUTOMOTIVE_NAMES)
BrandsFashionProvider = _make_brands_provider("culture:brands:fashion", FASHION_NAMES)
BrandsFoodProvider = _make_brands_provider("culture:brands:food & drink", FOOD_AND_DRINK_NAMES)
BrandsAirlinesProvider = _make_brands_provider("culture:brands:airlines", AIRLINES_NAMES)


# -- Register all --

register(PaintingMovementsProvider())
register(PaintersProvider())
register(PaintingsProvider())
register(CharStarWarsProvider())
register(CharLotrProvider())
register(CharHPProvider())
register(CharDisneyProvider())
register(CharMarvelProvider())
register(CharDCProvider())
# Anime is hidden: with no Fandom wiki its pictures would come from Wikipedia,
# where anime characters' images are all non-free (fair use), and the engine
# takes only free ones, so every card failed. Register it again once it has a
# source of pictures.
# register(CharAnimeProvider())
register(ActorsProvider())
register(DirectorsProvider())
register(MoviePostersProvider())
register(MovieScenesProvider())
register(TVShowsProvider())
register(AlbumsProvider())
register(InstrumentsProvider())
register(SportsAllProvider())
register(SummerOlympicsProvider())
register(WinterOlympicsProvider())
register(WorldCupsProvider())
register(EurosProvider())
register(FootballClubsProvider())
register(BrandsTechProvider())
register(BrandsAutoProvider())
register(BrandsFashionProvider())
register(BrandsFoodProvider())
register(BrandsAirlinesProvider())
