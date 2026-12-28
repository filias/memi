"""What each category is, for its landing page, side panel and search snippet.

Read by MemiConfig(category_descriptions=...). Each says what the card shows
and what to answer, with a few of the names people search for; {count} is the
category's size, kept current by the engine. Under ~160 characters, so the
search snippet shows it whole.
"""

DESCRIPTIONS = {
    # -- Art --
    "culture:art:movements": "Name the art movement from a painting: {count} styles, from Gothic art and the Renaissance to Impressionism, Cubism and Pop art.",
    "culture:art:painters": "Who is it? Recognise {count} famous painters from their portraits, from Dürer and Caravaggio to Van Gogh, Frida Kahlo and Picasso.",
    "culture:art:paintings": "Name {count} famous paintings, from the Mona Lisa and The Birth of Venus to The Starry Night and The Scream.",
    # -- Brands --
    "culture:brands:airlines": "Airline logos with their letters scrambled: can you still tell {count} carriers apart, from Lufthansa and KLM to Emirates?",
    "culture:brands:automotive": "Car logos with their letters scrambled: name {count} carmakers, from BMW and Mercedes-Benz to Volkswagen and Toyota.",
    "culture:brands:fashion": "Fashion logos with their letters scrambled: name {count} brands, from Louis Vuitton and Gucci to Chanel, Prada and Dior.",
    "culture:brands:food & drink": "Food and drink logos with their letters scrambled: name {count} brands, from Coca-Cola and Pepsi to McDonald's and Starbucks.",
    "culture:brands:tech": "Tech logos with their letters scrambled: name {count} companies, from Apple and Google to Microsoft and Amazon.",
    # -- Cinema --
    "culture:cinema:actors": "Who is it? Recognise {count} film actors, from silent stars like Charlie Chaplin and Greta Garbo to today's Hollywood.",
    "culture:cinema:directors": "Who is it? Recognise {count} film directors, from Alfred Hitchcock and Stanley Kubrick to Steven Spielberg and Quentin Tarantino.",
    "culture:cinema:characters:anime": "Name {count} anime and manga characters, from Goku and Pikachu to Naruto, Luffy and Totoro.",
    "culture:cinema:characters:dc": "Name {count} DC Comics heroes and villains, from Batman, Superman and Wonder Woman to the Joker and Harley Quinn.",
    "culture:cinema:characters:disney": "Name {count} Disney and Pixar characters, from Mickey Mouse and Simba to Elsa, Moana and Buzz Lightyear.",
    "culture:cinema:characters:harry potter": "Name {count} Harry Potter characters, from Harry, Hermione and Ron to Dumbledore, Snape and the ghosts of Hogwarts.",
    "culture:cinema:characters:lord of the rings": "Name {count} characters of The Lord of the Rings, The Hobbit and The Silmarillion, from Frodo and Gandalf to Gollum and Smaug.",
    "culture:cinema:characters:marvel": "Name {count} Marvel heroes and villains: the Avengers, the X-Men, the Guardians of the Galaxy, Spider-Man and Thanos.",
    "culture:cinema:characters:star wars": "Name {count} Star Wars characters from the films and series, from Luke, Leia and Darth Vader to Grogu and Ahsoka Tano.",
    "culture:cinema:movies:posters": "Guess the year from the poster: {count} films, from Metropolis and Citizen Kane to today's blockbusters.",
    "culture:cinema:movies:scenes": "Name the film from a single scene: {count} movies, from Metropolis and The Wizard of Oz to recent favourites.",
    "culture:cinema:tv shows:scenes": "Name the TV series from a single scene: {count} shows, from Breaking Bad and The Sopranos to Game of Thrones.",
    # -- Music --
    "culture:music:albums": "Name the album from its cover: {count} classic records, from Abbey Road and The Dark Side of the Moon to Nevermind and OK Computer.",
    "culture:music:instruments": "Name {count} musical instruments from around the world: strings, woodwinds, brass, percussion and keyboards, from the violin to the erhu.",
    # -- Sports --
    "culture:sports:sports": "Name {count} sports from a picture, from football, basketball and cricket to curling and fencing.",
    "culture:sports:football clubs": "Name {count} football clubs from their crests, from Arsenal and Real Madrid to Benfica, Juventus and River Plate.",
    "culture:sports:fifa world cup": "{count} FIFA World Cups from Uruguay 1930 on: name the host and the year from the tournament's poster or emblem.",
    "culture:sports:uefa euro": "{count} UEFA European Championships from France 1960 on: name the host and the year from the poster or logo.",
    "culture:sports:olympics:summer": "{count} Summer Olympic Games from Athens 1896 on: name the host city and the year from the poster or emblem.",
    "culture:sports:olympics:winter": "{count} Winter Olympic Games from Chamonix 1924 on: name the host city and the year from the poster or emblem.",
    # -- Geography --
    "geography:countries:flags": "The flags of all {count} countries. Name each one, or pick a continent: Africa, the Americas, Asia, Europe or Oceania.",
    "geography:countries:capitals": "The capital cities of all {count} countries: the globe shows the country, you name its capital. Play the world or one continent.",
    "geography:countries:shapes": "Name all {count} countries from their shape on the globe, from Afghanistan to Zimbabwe. Play the world or one continent.",
    "geography:countries:currencies": "The money of {count} countries: the globe shows the country, you name its currency, from the euro and the yen to the kwacha.",
    "geography:rivers": "Name {count} of the world's rivers from a map of their course, from the Danube and the Nile to the Amazon and the Mississippi.",
    "geography:road signs": "Name {count} road signs, from bends, give way and no overtaking to the signs that warn of bears and kiwis.",
    # -- History --
    "history:events": "Name {count} moments in history from a painting or photo, from the Battle of Thermopylae to the Moon landing. Pick an era or region.",
    "history:monuments": "Name {count} famous monuments and landmarks, from the Acropolis and the Alhambra to the Taj Mahal and the Eiffel Tower.",
    "history:people": "Who is it? Recognise {count} people who shaped history: scientists, explorers, artists, musicians, writers, leaders, actors and athletes.",
    # -- Nature --
    "nature:animals": "Name {count} animals from photos: mammals, birds, reptiles, amphibians, sea life, insects, dog and cat breeds, and dinosaurs.",
    "nature:landscapes": "Name {count} natural wonders, from Angel Falls and El Capitan to Mount Vesuvius, the Perito Moreno Glacier and the Amazon rainforest.",
    "nature:plants:flowers": "Name {count} flowers from photos, from asters, begonias and carnations to orchids, roses and tulips.",
    "nature:plants:fruits & vegetables": "Name {count} fruits and vegetables, from apples and bananas to durian and rambutan.",
    "nature:plants:houseplants": "Name {count} houseplants, from African violets and aloe vera to monsteras, pothos and snake plants.",
    "nature:plants:other": "Cacti, succulents, carnivorous plants, ferns, mosses and other unusual plants, from the old man cactus to Rafflesia: name {count}.",
    "nature:plants:trees": "Name {count} trees from photos, from alder, ash and beech to oak, baobab and giant sequoia.",
    "nature:rocks & minerals": "Name {count} rocks, minerals and gemstones, from quartz, pyrite and galena to granite and diamond.",
    "nature:space:deep space": "Name {count} stars, nebulae and galaxies, from Sirius, Betelgeuse and Polaris to the Orion Nebula and the Andromeda Galaxy.",
    "nature:space:solar system": "Name {count} planets, moons and other bodies of the Solar System, from Mercury and Venus to Pluto.",
    # -- Science --
    "science:bones": "Name {count} bones of the human skeleton, from the skull's frontal and parietal bones to the femur.",
    "science:formulas": "Name {count} formulas of maths and science, from the area of a circle and Pythagoras' theorem to physics and chemistry.",
    "science:materials": "Name {count} materials from a close-up, from copper and bronze to cast iron, porcelain, bamboo, wool and reinforced concrete.",
    "science:periodic table": "All {count} elements of the periodic table: see the symbol and atomic number, name the element, from hydrogen to oganesson.",
    "science:sequences": "Finish {count} number sequences: even and odd numbers, multiples, powers, primes, Fibonacci and other famous series.",
}
