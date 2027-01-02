"""People shown as they're best known, not as they look today.

Wikipedia's lead picture of a living person is usually a recent one: Mick
Jagger at 79, Nadia Comăneci at 65. For people famous decades ago (rock and
pop stars, film stars of the 60s to 80s, athletes long retired) the card shows
a photograph from those years instead: a Wikimedia Commons file, each free to
use (public domain, CC0 or CC BY/BY-SA, credited on Commons). Chosen by hand
from each person's Commons category; the answer and "know more" still come
from their Wikipedia article.
"""

from memi_engine import images

PHOTOS = {
    "Al Pacino": "Al Pacino - Hummel.jpg",
    "Alain Prost": "Alain Prost (1984).jpg",
    "Angus Young": "Angus Young - Manchester Apollo - 1982.jpg",
    "Arnold Schwarzenegger": "Arnold Schwarzenegger 1984 (shoulder crop).jpg",
    "Bill Murray": "Bill Murray 1989 (cropped).jpg",
    "Billie Jean King": "Billie Jean King in the West Sitting Hall at the White House - NARA - 45644199.jpg",
    "Billy Joel": "Billy Joel \"The Stranger\" 1977 press photo.jpg",
    "Bob Dylan": "Bob Dylan 1963.jpg",
    "Bobby Orr": "Bobby-Orr-1970s.jpg",
    "Brad Pitt": "Brad Pitt PF.jpg",
    "Brian May": "Queen News Of The World (1977 Press Kit Photo 05) Brian May (cropped).jpg",
    "Bruce Springsteen": "Bruce Springsteen 1988.jpg",
    "Carl Lewis": "Carl Lewis 1996.jpg",
    "Cat Stevens": "Cat Stevens (1972).png",
    "Catherine Deneuve": "Catherine Deneuve (1966) (cropped).png",
    "Cyndi Lauper": "Cyndi Lauper 1984 promotional photograph from Portrait Records.jpg",
    "David Byrne": "David-Byrne 1978.jpg",
    "David Gilmour": "David Gilmour - 1984, Abou Face tour.jpg",
    "Dawn Fraser": "Dawn Fraser 1960b.jpg",
    "Diana Ross": "Diana Ross 1976.jpg",
    "Dustin Hoffman": "Dustin Hoffman - 1968.jpg",
    "Elton John": "Elton John 1980.png",
    "Faye Dunaway": "Faye Dunaway - 1971 - PBS.JPG",
    "Garfield Sobers": "Garfield Sobers, 1956.jpg",
    "Gordon Banks": "Gordon Banks en 1970.jpg",
    "Ilie Năstase": "Elie Nastase en 1973.jpg",
    "Jackie Stewart": "Anefo 924-6616 Jackie Stewart, Zandvoort 18.06.1971 (cropped).jpg",
    "Jane Fonda": "Jane Fonda 1963.jpg",
    "Jimmy Connors": "Jimmy Connors 2 (1978).jpg",
    "Jimmy Page": "Led Zeppelin - Jimmy Page (1977).jpg",
    "Joan Baez": "Joan Baez, gtfy.00430.jpg",
    "Joni Mitchell": "Joni Mitchell in 1974.jpg",
    "Kareem Abdul-Jabbar": "Kareem Abdul-Jabbar 1975.jpeg",
    "Keith Richards": "Aankomst van de Rolling Stones op Schiphol, Bestanddeelnr 916-7420 (Keith Richards crop).jpg",
    "Kipchoge Keino": "Kipchoge Keino c1967.jpg",
    "Mark Knopfler": "Dire Straits 1983 Zagreb 3.jpg",
    "Mark Spitz": "Mark Spitz 1972c.jpg",
    "Martina Navratilova": "Martina Navrátilová Filderstadt 1987 (cropped).jpg",
    "Mick Jagger": "Mick-Jagger-1965-Turku.jpg",
    "Nadia Comăneci": "Nadia Comăneci 1976b.jpg",
    "Omar Sharif": "Omar Sharif 1963.JPG",
    "Oscar Robertson": "Oscar Robertson 1960.jpeg",
    "Paul McCartney": "Paul-wa-portrait.jpg",
    "Pete Townshend": "Pete Townshend, The Who, Winterland, San Francisco, Mar 28, 1976 - 49 years ago - Flickr - wbaiv.jpg",
    "Phil Collins": "Phil Collins 1981.jpg",
    "Robert De Niro": "1990 Venice Film Festival Robert De Niro.jpg",
    "Rod Laver": "Rod Laver en 1973.jpg",
    "Ruud Gullit": "Ruud Gullit 1988.jpg",
    "Sally Field": "Sally Field (c. 1980) by Harry Langdon.png",
    "Sigourney Weaver": "Nancy Reagan and Sigourney Weaver in the State Dining Room during the State Dinner for King Fahd of Saudi Arabia - DPLA - daaf6f29365dd812275af3e1dc87e7e4 (cropped) (cropped).jpg",
    "Sophia Loren": "Actress-Sophia-Loren-on-arrival-in-Copenhagen-391853240829.jpg",
    "Stevie Nicks": "Stevie Nicks - 1977.jpg",
    "Stevie Wonder": "Stevie Wonder 1973.JPG",
    "Sting (musician)": "Sting Atlanta 12.jpg",
    "Sylvester Stallone": "John Rambo.jpg",
    "Tom Cruise": "Tom Cruise 2000.jpg",
}


def best_known(item: str) -> dict | None:
    """``item``'s card: its Wikipedia article, with the photograph above if any."""
    found = images.get_wikipedia_image(item)
    photo = PHOTOS.get(item)
    if not photo:
        return found
    picture = images.get_commons_file_image(photo)
    if not picture:
        return found
    return {**(found or {"name": item}), "image": picture["image"]}
