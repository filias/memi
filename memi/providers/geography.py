"""Geography providers: countries, rivers, road signs."""

from typing import ClassVar

from memi_engine import CategoryProvider, images, register

from memi import globes, rivermaps
from memi.categories.countries import (
    ALL as COUNTRY_LIST,
    CAPITALS,
    CONTINENTS as COUNTRY_CONTINENTS,
    CURRENCIES,
    DIFFICULTY as COUNTRY_DIFFICULTY,
)
from memi.categories.rivers import (
    ALL as RIVER_LIST,
    CONTINENTS as RIVER_CONTINENTS,
    LOCATIONS as RIVER_LOCATIONS,
)
from memi.categories.roadsigns import (
    ALL as SIGN_LIST,
    COMMONS_FILES as SIGN_FILES,
    KINDS as SIGN_KINDS,
    TEXTS as SIGN_TEXTS,
)


class CountryFlagsProvider(CategoryProvider):
    key = "geography:countries:flags"
    items = COUNTRY_LIST
    image_outline = True  # white flags (Japan, Cyprus) on a white card
    filters: ClassVar[dict[str, dict[str, list[str]]]] = {
        "continents": COUNTRY_CONTINENTS,
        "difficulty": COUNTRY_DIFFICULTY,
    }
    # The link preview's six flags (memi-engine's preview_items): chosen, not
    # left to the shuffle, which had picked Afghanistan's current flag.
    preview_items: ClassVar[list[str]] = [
        "Brazil", "Japan", "Canada", "Portugal", "South Korea", "Jamaica",
    ]

    def get_image(self, item):
        result = images.get_wikipedia_image("Flag of " + item)
        if result and result.get("image"):
            result["name"] = item
            return result
        return None


class CountryCapitalsProvider(CategoryProvider):
    key = "geography:countries:capitals"
    items = COUNTRY_LIST
    filters: ClassVar[dict[str, dict[str, list[str]]]] = {
        "continents": COUNTRY_CONTINENTS,
        "difficulty": COUNTRY_DIFFICULTY,
    }

    # Capitals whose plain name is a Wikipedia disambiguation page.
    capital_articles: ClassVar[dict[str, str]] = {
        "St. John's": "St. John's, Antigua and Barbuda",
        "Nassau": "Nassau, Bahamas",
        "Moroni": "Moroni, Comoros",
        "San José": "San José, Costa Rica",
        "St. George's": "St. George's, Grenada",
        "Georgetown": "Georgetown, Guyana",
        "Kingston": "Kingston, Jamaica",
        "Tripoli": "Tripoli, Libya",
        "Victoria": "Victoria, Seychelles",
    }

    def get_image(self, item):
        result = globes.get_country_globe(item, capital=True)
        if result:
            # The capital is the answer; the country is already the clue.
            result["name"] = CAPITALS.get(item, "Unknown")
        return result

    def get_clue(self, item):
        return item.removesuffix(" (country)")

    def get_wikipedia_title(self, item):
        # The panel describes the capital, the card's answer.
        capital = CAPITALS.get(item)
        if not capital:
            return None
        return ("en", self.capital_articles.get(capital, capital))


class CountryCurrenciesProvider(CategoryProvider):
    key = "geography:countries:currencies"
    items = COUNTRY_LIST
    filters: ClassVar[dict[str, dict[str, list[str]]]] = {
        "continents": COUNTRY_CONTINENTS,
        "difficulty": COUNTRY_DIFFICULTY,
    }

    def get_image(self, item):
        result = globes.get_country_globe(item)
        if result:
            currency = CURRENCIES.get(item, "Unknown")
            currency_name = currency.split("(")[0].strip()
            result["clue"] = item.removesuffix(" (country)")
            result["name"] = currency_name
            if "(" in currency:
                result["tag"] = currency.split("(")[1].rstrip(")")
            img = images.get_wikipedia_image(currency_name)
            if img and img.get("image"):
                result["reveal_image"] = img["image"]
            return result
        return None

    def get_clue(self, item):
        return item.removesuffix(" (country)")

    def get_wikipedia_title(self, item):
        # The answer is the currency; the card is the country's shape.
        currency = CURRENCIES.get(item, "").split("(")[0].strip()
        return ("en", currency) if currency else None


class CountryShapesProvider(CategoryProvider):
    key = "geography:countries:shapes"
    items = COUNTRY_LIST
    filters: ClassVar[dict[str, dict[str, list[str]]]] = {
        "continents": COUNTRY_CONTINENTS,
        "difficulty": COUNTRY_DIFFICULTY,
    }

    def get_image(self, item):
        return globes.get_country_globe(item)

    def get_wikipedia_title(self, item):
        # The card is a country shape with no article link.
        return ("en", item)


# Rivers whose item name isn't their English Wikipedia article.
RIVER_WIKIPEDIA = {
    "Clyde (river)": "River Clyde",
    "Shannon (river)": "River Shannon",
}


class RiversProvider(CategoryProvider):
    key = "geography:rivers"
    items = RIVER_LIST
    filters: ClassVar[dict[str, dict[str, list[str]]]] = {
        "continents": RIVER_CONTINENTS,
    }

    footers: ClassVar[list[str]] = ["osm"]

    def get_image(self, item):
        return rivermaps.get_river_map(item)

    def get_wikipedia_title(self, item):
        # The card is a river map with no article link. No map in the panel:
        # a river's Wikidata point is a single spot on it (often its mouth).
        return ("en", RIVER_WIKIPEDIA.get(item, item))

    def get_tag(self, item):
        return RIVER_LOCATIONS.get(item)


class RoadSignsProvider(CategoryProvider):
    key = "geography:road signs"
    items = SIGN_LIST
    light_bg = True
    override_name = True

    def get_image(self, item):
        commons_file = SIGN_FILES.get(item)
        if commons_file:
            return images.get_commons_file_image(commons_file)
        return None

    def get_tag(self, item):
        return SIGN_KINDS.get(item)

    def get_details(self, item):
        text = SIGN_TEXTS.get(item)
        return {"text": text} if text else None


register(CountryFlagsProvider())
register(CountryCapitalsProvider())
register(CountryCurrenciesProvider())
register(CountryShapesProvider())
register(RiversProvider())
register(RoadSignsProvider())
