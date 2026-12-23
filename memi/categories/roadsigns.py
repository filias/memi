"""Road signs of the Vienna Convention, the shared set used across Europe and
in many countries beyond. Pictures are the convention's own drawings on
Wikimedia Commons (public domain), all in one style: red-bordered triangles
for warnings, red circles for prohibitions, blue circles for orders, blue
panels for information. Only signs whose meaning is in the picture, not
written on it.

And for fun, animal warnings from around the world, from kangaroos to
hippos, each tagged with its country.
"""

# (name, Commons file without the "Vienna Convention road sign " prefix, kind)
SIGNS = [
    # Warning: a red-bordered triangle
    ("Bend to the left", "Aa-1a-V1.svg", "warning"),
    ("Bend to the right", "Aa-1b-V1.svg", "warning"),
    ("Double bend", "Aa-1c-V1.svg", "warning"),
    ("Steep descent", "Aa-2a-V1-1.svg", "warning"),
    ("Steep ascent", "Aa-3a-V1-1.svg", "warning"),
    ("Road narrows", "Aa-4a-V1.svg", "warning"),
    ("Opening bridge", "Aa-5-V1.svg", "warning"),
    ("Quayside or river bank", "Aa-6-V1.svg", "warning"),
    ("Speed bump", "Aa-7b-V1.svg", "warning"),
    ("Dip in the road", "Aa-7c-V1.svg", "warning"),
    ("Soft verges", "Aa-8-V1.svg", "warning"),
    ("Slippery road", "Aa-9-V1.svg", "warning"),
    ("Loose gravel", "Aa-10a-V1.svg", "warning"),
    ("Falling rocks", "Aa-11a-V1.svg", "warning"),
    ("Pedestrian crossing ahead", "Aa-12a-V1.svg", "warning"),
    ("Children", "Aa-13-V1.svg", "warning"),
    ("Cyclists", "Aa-14-V1.svg", "warning"),
    ("Cattle", "Aa-15a-V1.svg", "warning"),
    ("Wild animals", "Aa-15b-V1.svg", "warning"),
    ("Road works", "Aa-16-V1.svg", "warning"),
    ("Traffic lights ahead", "Aa-17a-V1.svg", "warning"),
    ("Crossroads", "Aa-18a-V1.svg", "warning"),
    ("T-junction", "Aa-18e-V1.svg", "warning"),
    ("Give way ahead", "Aa-20-V1.svg", "warning"),
    ("Stop ahead", "Aa-21a-V1.svg", "warning"),
    ("Roundabout ahead", "Aa-22-V1.svg", "warning"),
    ("Two-way traffic", "Aa-23-V1.svg", "warning"),
    ("Traffic queues", "Aa-24-V1-1.svg", "warning"),
    ("Level crossing with barriers", "Aa-25-V1.svg", "warning"),
    ("Level crossing without barriers", "Aa-26a-V1.svg", "warning"),
    ("Railway crossing", "A-28a-V1.svg", "warning"),
    ("Trams", "Aa-27-V1.svg", "warning"),
    ("Low-flying aircraft", "Aa-30-V1-1.svg", "warning"),
    ("Crosswind", "Aa-31-V1-1.svg", "warning"),
    ("Snow or ice", "Aa-34-V1.svg", "warning"),
    ("Other danger", "Aa-32-V1.svg", "warning"),
    # Priority
    ("Give way", "B1-V1.svg", "priority"),
    ("Stop", "B2a.svg", "priority"),
    ("Priority road", "B3-V1.svg", "priority"),
    ("End of priority road", "B4-V1.svg", "priority"),
    ("Give way to oncoming traffic", "B5-V1.svg", "priority"),
    ("Priority over oncoming traffic", "B6.svg", "priority"),
    # Prohibition: a red circle
    ("No entry", "C1a-V1.svg", "prohibition"),
    ("No vehicles", "C2-V1.svg", "prohibition"),
    ("No cars", "C3a-V1-1.svg", "prohibition"),
    ("No motorcycles", "C3b-V1-1.svg", "prohibition"),
    ("No bicycles", "C3c-V1-1.svg", "prohibition"),
    ("No trucks", "C3e-V1-1.svg", "prohibition"),
    ("No dangerous goods", "C3h-V1-1.svg", "prohibition"),
    ("No pedestrians", "C3i-V1-1.svg", "prohibition"),
    ("No horse-drawn vehicles", "C3j-V1-1.svg", "prohibition"),
    ("No handcarts", "C3k-V1-1.svg", "prohibition"),
    ("No tractors", "C3l-V1-1.svg", "prohibition"),
    ("Width limit", "C5-V1.svg", "prohibition"),
    ("Height limit", "C6-V1.svg", "prohibition"),
    ("Weight limit", "C7-V1.svg", "prohibition"),
    ("Length limit", "C9-V1.svg", "prohibition"),
    ("No left turn", "C11a-V1.svg", "prohibition"),
    ("No right turn", "C11b-V1.svg", "prohibition"),
    ("No U-turn", "C12-V1.svg", "prohibition"),
    ("No overtaking", "C13aa-V1.svg", "prohibition"),
    ("No overtaking by trucks", "C13ba-V1.svg", "prohibition"),
    ("Speed limit", "C14-V1-50.svg", "prohibition"),
    ("No horns", "C15-V1.svg", "prohibition"),
    ("End of all restrictions", "C17a-V1-1.svg", "prohibition"),
    ("End of speed limit", "C17b-V1-1.svg", "prohibition"),
    ("End of no overtaking", "C17c-V1-1.svg", "prohibition"),
    ("No parking", "C18-V1.svg", "prohibition"),
    ("No stopping", "C19.svg", "prohibition"),
    # Mandatory: a blue circle
    ("Ahead only", "D1a-V1.svg", "mandatory"),
    ("Keep left", "D2a-V1.svg", "mandatory"),
    ("Roundabout", "D3a.svg", "mandatory"),
    ("Cycle path", "D4a.svg", "mandatory"),
    ("Footpath", "D5a.svg", "mandatory"),
    ("Bridleway", "D6a.svg", "mandatory"),
    ("Minimum speed", "D7.svg", "mandatory"),
    ("Snow chains required", "D9a.svg", "mandatory"),
    ("Shared path for bikes and pedestrians", "D11ba.svg", "mandatory"),
    # Information: a blue panel
    ("One-way road", "E3a.svg", "information"),
    ("Motorway", "E5a-V1.svg", "information"),
    ("End of motorway", "E5b-V1.svg", "information"),
    ("Road for motor vehicles", "E6a-V1.svg", "information"),
    ("Tunnel", "E11a.svg", "information"),
    ("Hospital", "E13a.svg", "information"),
    ("Parking", "E14a.svg", "information"),
    ("Bus stop", "E15.svg", "information"),
    ("Tram stop", "E16.svg", "information"),
    ("Dead end", "G13.svg", "information"),
    ("Emergency exit", "G23a-V1.svg", "information"),
    # Services
    ("First aid", "F1a-V1.svg", "services"),
    ("Breakdown service", "F2-V1.svg", "services"),
    ("Telephone", "F3-V1.svg", "services"),
    ("Filling station", "F4-V1.svg", "services"),
    ("Hotel", "F5-V1.svg", "services"),
    ("Restaurant", "F6-V1.svg", "services"),
    ("Café", "F7-V1.svg", "services"),
    ("Picnic site", "F8-V1.svg", "services"),
    ("Campsite", "F10-V1.svg", "services"),
    ("Caravan site", "F11-V1.svg", "services"),
    ("Fire extinguisher", "F18-V1.svg", "services"),
]

# Animal warnings from around the world: (name, Commons file, country, text).
ANIMALS = [
    (
        "Kangaroos",
        "Australia road sign W5-29.svg",
        "Australia",
        (
            "Kangaroos are most active at dawn and dusk, when they bound across "
            "Australia's country roads."
        ),
    ),
    (
        "Koalas",
        "AU road sign W5-47.svg",
        "Australia",
        (
            "Koalas come down from their trees to move to new ones, and often cross "
            "roads at night."
        ),
    ),
    (
        "Wombats",
        "AU road sign W5-48.svg",
        "Australia",
        (
            "Wombats are heavy, low and hard to see in the dark, when they wander "
            "across country roads."
        ),
    ),
    (
        "Cassowaries",
        "AU-QLD road sign TC9866.svg",
        "Australia",
        (
            "Cassowaries, tall flightless birds of Queensland's rainforest, are "
            "endangered, and cars are one of the main dangers to them."
        ),
    ),
    (
        "Moose",
        "Sweden road sign A19-1.svg",
        "Sweden",
        (
            "A moose's long legs put its heavy body at windscreen height, which "
            "makes hitting one so dangerous."
        ),
    ),
    (
        "Reindeer",
        "Finland road sign A20.2.svg",
        "Finland",
        "In Lapland reindeer graze free and stand on the road, in no hurry to move.",
    ),
    (
        "Wild boar",
        "Sweden road sign A19-7.svg",
        "Sweden",
        "Wild boar roam at night in groups: where one crosses, more usually follow.",
    ),
    (
        "Polar bears",
        "Norwegian-road-sign-polar-bear.svg",
        "Norway",
        (
            "On Svalbard, Norway's Arctic islands, polar bears can turn up anywhere, "
            "even at the edge of town."
        ),
    ),
    (
        "Bears",
        "MUTCD W11-16.svg",
        "United States",
        "Black bears and grizzlies cross roads in parks and forests. Stay in the car.",
    ),
    (
        "Bison",
        "CA-BC road sign W-064-8.svg",
        "Canada",
        (
            "Wood bison graze along the Alaska Highway in northern Canada, and "
            "their dark coats are hard to see at night."
        ),
    ),
    (
        "Mountain goats",
        "CA-BC road sign W-064-7.svg",
        "Canada",
        (
            "Mountain goats come down to the roads of the Rockies to lick the salt "
            "left from winter."
        ),
    ),
    (
        "Capybaras",
        "Colombia road sign SP-49 (capybara).svg",
        "Colombia",
        (
            "The capybara, the world's largest rodent, lives by rivers and "
            "wetlands and crosses the roads between them."
        ),
    ),
    (
        "Snakes",
        "Colombia road sign SP-49 (snake).svg",
        "Colombia",
        "Snakes like to lie on roads, which keep the warmth of the sun.",
    ),
    (
        "Lynx",
        "France road sign A15b lynx.svg",
        "France",
        (
            "The lynx is rare in France, found in the Jura, the Vosges and the "
            "Alps, and cars are one of the main dangers to it."
        ),
    ),
    (
        "Monkeys",
        "Japan road sign 214-2 Monkey.svg",
        "Japan",
        (
            "Japanese macaques, the snow monkeys, live further north than any "
            "other monkey and sometimes sit on mountain roads."
        ),
    ),
    (
        "Raccoon dogs",
        "Japan road sign 214-2 Raccoon-dog.svg",
        "Japan",
        (
            "The tanuki, a wild dog of Japanese folk tales, is one of the animals "
            "most often hit by cars in Japan."
        ),
    ),
    (
        "Panthers",
        "Lee County, FL W11-18.svg",
        "United States",
        (
            "Only a couple of hundred Florida panthers are left, and cars kill "
            "more of them than anything else."
        ),
    ),
    (
        "Alligators",
        "Sanibel, Fl - Road sign - Warning - Alligator xing 1.svg",
        "United States",
        (
            "In Florida alligators cross roads on their way between ponds, canals "
            "and lakes."
        ),
    ),
    (
        "Seals",
        "NZ road sign W18-3.5.svg",
        "New Zealand",
        (
            "Fur seals come ashore on New Zealand's coasts and sometimes rest on "
            "roads by the sea."
        ),
    ),
    (
        "Penguins",
        "NZ road sign W18-3.8.svg",
        "New Zealand",
        (
            "Little penguins waddle across coastal roads in New Zealand between "
            "the sea and their nests."
        ),
    ),
    (
        "Kiwi",
        "NZ road sign W18-3.9.svg",
        "New Zealand",
        "The kiwi, New Zealand's national bird, cannot fly and comes out at night.",
    ),
    (
        "Warthogs",
        "SADC road sign TW358.svg",
        "Southern Africa",
        (
            "Warthogs graze along roadsides and run off with their tails straight "
            "up in the air."
        ),
    ),
    (
        "Elephants",
        "SADC road sign W357.svg",
        "Southern Africa",
        (
            "An elephant always has right of way: keep your distance and wait for "
            "the herd to cross."
        ),
    ),
    (
        "Hippos",
        "SADC road sign W359.svg",
        "Southern Africa",
        (
            "Hippos leave the water at night to graze, and walk the roads near "
            "rivers and lakes."
        ),
    ),
    (
        "Hedgehogs",
        "UK traffic sign 551.3.svg",
        "United Kingdom",
        "A scared hedgehog rolls into a ball, which does not help it on a road.",
    ),
    (
        "Ducks",
        "UK traffic sign 551.2.svg",
        "United Kingdom",
        (
            "Ducks cross roads near ponds and rivers, in spring with a line of "
            "ducklings behind them."
        ),
    ),
    (
        "Pandas",
        "China road sign 警 13-2.svg",
        "China",
        (
            "Giant pandas live in the mountains of western China, where roads run "
            "through their reserves."
        ),
    ),
    (
        "Camels",
        "SA road sign - Camels crossing.svg",
        "Saudi Arabia",
        (
            "Camels roam the desert freely, and like a moose, a camel's body is at "
            "windscreen height."
        ),
    ),
    (
        "Cats",
        "Taiwan road sign w37 cat walking.svg",
        "Taiwan",
        "Taiwan has its own sign for cats on the road.",
    ),
    (
        "Sheep",
        "Iceland road sign A11.37.svg",
        "Iceland",
        "Iceland's sheep roam free all summer and often stand on the road.",
    ),
]

# A sentence for the details panel: what the sign tells a driver.
TEXTS = {
    "Bend to the left": (
        "A sharp bend to the left is coming up. Slow down before it, not in it."
    ),
    "Bend to the right": (
        "A sharp bend to the right is coming up, and the road beyond it is hidden until you are in it."
    ),
    "Double bend": "Two bends in a row. The picture shows which way the first one turns.",
    "Steep descent": (
        "A steep hill down. The number is the slope: 10% means a drop of 10 metres for every 100 metres along. Use a low gear."
    ),
    "Steep ascent": "A steep hill up. The number is the slope in per cent.",
    "Road narrows": (
        "The road gets narrower on both sides. Let oncoming traffic through if there is no room for two."
    ),
    "Opening bridge": (
        "A bridge ahead lifts or swings open to let ships through, so the road may close for a while."
    ),
    "Quayside or river bank": (
        "The road runs out at the edge of a quay or river bank, with water beyond it."
    ),
    "Speed bump": "A raised hump across the road, built to slow traffic down.",
    "Dip in the road": (
        "A sudden hollow in the road. Take it slowly, and look out for water at the bottom after rain."
    ),
    "Soft verges": (
        "The edges of the road are soft and may give way under a car's wheels."
    ),
    "Slippery road": "The road can be slippery from rain, ice, oil or mud. Brake gently.",
    "Loose gravel": (
        "Loose chippings on the road can fly up from tyres and make braking harder."
    ),
    "Falling rocks": "Rocks may fall from the slope above, or already lie on the road.",
    "Pedestrian crossing ahead": (
        "A pedestrian crossing is coming up. Be ready to stop for people crossing."
    ),
    "Children": "Children may be about, often near a school or a playground.",
    "Cyclists": "Cyclists may cross or join the road here.",
    "Cattle": "Farm animals may be on the road, often being herded across it.",
    "Wild animals": "Deer and other wild animals may cross, most often at dawn and dusk.",
    "Road works": "Work on the road ahead: expect workers, machines and narrower lanes.",
    "Traffic lights ahead": "Traffic lights ahead, where you might not see them in time.",
    "Crossroads": (
        "A crossroads ahead with no priority road, where in most countries you give way to traffic from the right."
    ),
    "T-junction": "The road ends ahead at a junction, where you turn left or right.",
    "Give way ahead": "A give way sign is coming up at the next junction.",
    "Stop ahead": (
        "A stop sign is coming up. You will have to stop completely at the junction."
    ),
    "Roundabout ahead": (
        "A roundabout is coming up. Traffic goes round it the way the arrows point."
    ),
    "Two-way traffic": "The road changes to two-way traffic, often after a one-way stretch.",
    "Traffic queues": "Traffic often queues ahead. Be ready to stop.",
    "Level crossing with barriers": (
        "A railway crossing ahead, with barriers that close when a train comes."
    ),
    "Level crossing without barriers": (
        "A railway crossing ahead with no barriers. Look and listen for trains yourself."
    ),
    "Railway crossing": (
        "The St Andrew's cross stands right at the tracks. A train always goes first."
    ),
    "Trams": (
        "Tram lines cross or run along the road. A tram cannot swerve and needs a long way to stop."
    ),
    "Low-flying aircraft": (
        "Planes fly low over the road here, near the end of a runway, and their sudden noise can startle drivers."
    ),
    "Crosswind": (
        "Strong winds can blow across the road, often on bridges and open ground. The picture is a windsock."
    ),
    "Snow or ice": "The road may be icy or covered in snow.",
    "Other danger": (
        "A danger with no sign of its own. A plate under it usually says what it is."
    ),
    "Give way": (
        "Let the traffic on the road you are joining go first. No other sign has its point-down triangle, so it is known even from behind or under snow."
    ),
    "Stop": (
        "Stop completely at the line, then go when the way is clear. No other sign is eight-sided, so it is known even from behind or under snow."
    ),
    "Priority road": (
        "You are on a priority road: traffic from side roads has to give way to you."
    ),
    "End of priority road": (
        "The priority road ends here, and the usual rules apply at the junctions after it."
    ),
    "Give way to oncoming traffic": (
        "A narrow stretch where oncoming traffic goes first. Your direction is the red arrow."
    ),
    "Priority over oncoming traffic": (
        "A narrow stretch where you go first. Oncoming traffic, the red arrow, has to wait."
    ),
    "No entry": (
        "No vehicle may go in this way, often the wrong end of a one-way street."
    ),
    "No vehicles": (
        "Closed to all vehicles in both directions. An empty red circle bans everything."
    ),
    "No cars": "Closed to cars and other motor vehicles, apart from motorcycles.",
    "No motorcycles": "Closed to motorcycles.",
    "No bicycles": "Closed to bicycles.",
    "No trucks": (
        "Closed to goods vehicles. A plate may give the weight above which the ban applies."
    ),
    "No dangerous goods": (
        "Closed to vehicles carrying dangerous goods, which carry the orange plate in the picture."
    ),
    "No pedestrians": "People may not walk here.",
    "No horse-drawn vehicles": "Closed to carts and carriages pulled by animals.",
    "No handcarts": "Closed to carts pushed or pulled by hand.",
    "No tractors": "Closed to tractors and other slow farm vehicles.",
    "Width limit": "No vehicles wider than the width shown.",
    "Height limit": "No vehicles taller than the height shown, often before a low bridge.",
    "Weight limit": (
        "No vehicles heavier than the weight shown, often before a weak bridge."
    ),
    "Length limit": "No vehicles longer than the length shown.",
    "No left turn": "Turning left is not allowed at the next junction.",
    "No right turn": "Turning right is not allowed at the next junction.",
    "No U-turn": "Turning round to go back the way you came is not allowed.",
    "No overtaking": (
        "Do not overtake other motor vehicles. The red car is the one overtaking."
    ),
    "No overtaking by trucks": (
        "Trucks may not overtake other motor vehicles here, though cars still can."
    ),
    "Speed limit": (
        "The highest speed allowed, in kilometres an hour, or miles an hour in the UK."
    ),
    "No horns": "Do not sound your horn, except to avoid an accident.",
    "End of all restrictions": (
        "Every limit signed before, such as a speed limit or no overtaking, ends here. In the UK this sign means the national speed limit."
    ),
    "End of speed limit": "The speed limit shown, greyed out, ends here.",
    "End of no overtaking": "Overtaking is allowed again.",
    "No parking": "You may stop briefly to let people in or out, but not park.",
    "No stopping": "You may not stop at all, not even for a moment.",
    "Ahead only": "Traffic must go straight on. Turning is not allowed.",
    "Keep left": (
        "Pass the obstacle, such as a traffic island, on the side the arrow points to."
    ),
    "Roundabout": "Traffic must go round the way the arrows point.",
    "Cycle path": "A path for bicycles only.",
    "Footpath": "A path for people on foot only.",
    "Bridleway": "A path for people on horseback.",
    "Minimum speed": (
        "You must drive at least this fast, unless traffic or weather stops you. Blue means an order, red a limit."
    ),
    "Snow chains required": "Snow chains must be fitted from here on.",
    "Shared path for bikes and pedestrians": "A path that people on foot and on bicycles share.",
    "One-way road": "Traffic on this road goes only the way the arrow points.",
    "Motorway": (
        "A motorway starts here, for fast motor vehicles only: no walking, cycling or tractors."
    ),
    "End of motorway": "The motorway ends here, and its rules with it.",
    "Road for motor vehicles": "A fast road like a smaller motorway, open only to motor vehicles.",
    "Tunnel": "A tunnel begins here. Turn on your headlights.",
    "Hospital": "A hospital is near. Keep the noise down.",
    "Parking": "A place where parking is allowed.",
    "Bus stop": "Buses stop here.",
    "Tram stop": "Trams stop here.",
    "Dead end": "The road has no way through. The red bar is where it ends.",
    "Emergency exit": (
        "The way out to safety, mostly in tunnels. The same running figure marks emergency exits in buildings."
    ),
    "First aid": (
        "A first aid post nearby. Some countries use a red crescent in place of the cross."
    ),
    "Breakdown service": "A garage or breakdown service nearby. The picture is a spanner.",
    "Telephone": "A public telephone nearby, a sign from before mobile phones.",
    "Filling station": "A place to buy fuel nearby.",
    "Hotel": "A hotel or motel nearby.",
    "Restaurant": "A restaurant nearby.",
    "Café": "A café or a place for drinks and snacks nearby.",
    "Picnic site": "A place to stop and eat outdoors, with tables.",
    "Campsite": "A site for tents.",
    "Caravan site": "A site for caravans and camper vans.",
    "Fire extinguisher": "A fire extinguisher kept by the road, usually in a tunnel.",
}

PREFIX = "Vienna Convention road sign "
ALL = [s[0] for s in SIGNS] + [a[0] for a in ANIMALS]
COMMONS_FILES = {s[0]: PREFIX + s[1] for s in SIGNS} | {a[0]: a[1] for a in ANIMALS}
# The tag: a sign's kind, or for an animal sign its country.
KINDS = {s[0]: s[2] for s in SIGNS} | {a[0]: a[2] for a in ANIMALS}
TEXTS |= {a[0]: a[3] for a in ANIMALS}
