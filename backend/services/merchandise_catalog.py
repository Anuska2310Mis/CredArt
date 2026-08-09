"""Bank rewards merchandise catalogue — Layer 1 mock data.

Mirrors the merchandise store a rewards platform (Kobie-style) already runs for
banks: a fixed catalogue of physical products priced directly in points
("Starting At 5,830 Points"). CredArt is the AI layer on top — it searches this
catalogue conversationally instead of making the user browse a grid.

All prices here are the deterministic source of truth (the LLM never invents
them). Points prices are catalogue-wide (same for every card), exactly like the
bank's own merchandise store.
"""

from __future__ import annotations

import re

# Each product: stable id, display title, brand, points price (catalogue-wide),
# realistic cash value (₹, for effective-value display/scoring), an emoji icon
# (offline-safe stand-in for the store's product photo), search keywords, a
# `category` (used to widen a narrow search to its shelf), and a `popular` flag
# used to surface bestsellers when a search misses.
PRODUCTS: list[dict] = [
    {"id": "merch_grill_10pc", "title": "10-Piece Premium Grilling Set", "brand": "Cuisinart",
     "points": 12910, "value_inr": 3225, "icon": "🍖", "popular": False, "category": "kitchen",
     "keywords": ["grill", "grilling", "bbq", "barbecue", "outdoor", "cooking"],
     "blurb": "Stainless-steel grill tools in a carry case"},
    {"id": "merch_grill_13pc", "title": "13-Piece Wooden Handle Grilling Set", "brand": "Cuisinart",
     "points": 5830, "value_inr": 1450, "icon": "🍢", "popular": True, "category": "kitchen",
     "keywords": ["grill", "grilling", "bbq", "barbecue", "outdoor", "cooking"],
     "blurb": "Wood-handle grill set for weekend cookouts"},
    {"id": "merch_boat_bag", "title": "Captain's Boat Bag — Navy", "brand": "Lands' End",
     "points": 5270, "value_inr": 1320, "icon": "👜", "popular": False, "category": "travel",
     "keywords": ["bag", "tote", "boat", "beach", "carry", "travel bag"],
     "blurb": "Rugged canvas tote for travel and beach days"},
    {"id": "merch_coffee_center", "title": "Coffee Center™ 12-Cup Coffeemaker + Single-Serve Brewer", "brand": "Cuisinart",
     "points": 26870, "value_inr": 6700, "icon": "☕", "popular": True, "category": "kitchen",
     "keywords": ["coffee", "coffee maker", "coffeemaker", "brewer", "espresso", "kitchen"],
     "blurb": "Carafe + single-serve brewing in one machine"},
    {"id": "merch_fabric_steamer", "title": "Compact Fabric Steamer", "brand": "Conair",
     "points": 6400, "value_inr": 1600, "icon": "👔", "popular": False, "category": "home",
     "keywords": ["steamer", "fabric", "iron", "clothes", "garment", "wrinkle"],
     "blurb": "Travel-size steamer, wrinkle-free in minutes"},
    {"id": "merch_water_jet", "title": "Interplak® Dental Water Jet", "brand": "Conair",
     "points": 3720, "value_inr": 930, "icon": "🦷", "popular": False, "category": "wellness",
     "keywords": ["dental", "water jet", "flosser", "oral", "teeth", "wellness"],
     "blurb": "Countertop water flosser for daily care"},
    {"id": "merch_heating_pad", "title": "Massaging Heating Pad", "brand": "HoMedics",
     "points": 7140, "value_inr": 1780, "icon": "🌡️", "popular": False, "category": "wellness",
     "keywords": ["heating pad", "massage", "massaging", "massager", "pain", "relief", "wellness", "back"],
     "blurb": "Heat + massage for sore muscles"},
    {"id": "merch_soundspa", "title": "Mini SoundSpa® Portable", "brand": "HoMedics",
     "points": 3390, "value_inr": 850, "icon": "🎵", "popular": True, "category": "wellness",
     "keywords": ["sound", "sleep", "white noise", "soundspa", "relax", "wellness"],
     "blurb": "Pocket white-noise machine for better sleep"},
    {"id": "merch_headphones", "title": "Wireless Over-Ear Headphones", "brand": "JBL",
     "points": 9450, "value_inr": 2360, "icon": "🎧", "popular": True, "category": "audio",
     "keywords": ["headphones", "headphone", "audio", "music", "wireless", "earphones", "electronics"],
     "blurb": "40-hour battery, deep bass, foldable"},
    {"id": "merch_earbuds", "title": "True Wireless Earbuds", "brand": "boAt",
     "points": 4980, "value_inr": 1245, "icon": "🎧", "popular": True, "category": "audio",
     "keywords": ["earbuds", "earphones", "tws", "audio", "music", "wireless", "electronics"],
     "blurb": "Compact buds with charging case"},
    {"id": "merch_smartwatch", "title": "Fitness Smartwatch", "brand": "Noise",
     "points": 8890, "value_inr": 2220, "icon": "⌚", "popular": True, "category": "wearable",
     "keywords": ["watch", "smartwatch", "fitness", "tracker", "wearable", "electronics"],
     "blurb": "Heart-rate, SpO₂ and sleep tracking"},
    {"id": "merch_air_fryer", "title": "Digital Air Fryer 4.2L", "brand": "Philips",
     "points": 19940, "value_inr": 4980, "icon": "🍟", "popular": True, "category": "kitchen",
     "keywords": ["air fryer", "airfryer", "fryer", "kitchen", "appliance", "cooking", "healthy"],
     "blurb": "Fry with air, not oil — one-touch presets"},
    {"id": "merch_mixer_grinder", "title": "750W Mixer Grinder — 3 Jars", "brand": "Bajaj",
     "points": 11960, "value_inr": 2990, "icon": "🥤", "popular": False, "category": "kitchen",
     "keywords": ["mixer", "grinder", "mixer grinder", "blender", "kitchen", "appliance"],
     "blurb": "Heavy-duty motor, wet & dry grinding"},
    {"id": "merch_luggage", "title": "Cabin Luggage 55cm — Hard Shell", "brand": "American Tourister",
     "points": 14360, "value_inr": 3590, "icon": "🧳", "popular": False, "category": "travel",
     "keywords": ["luggage", "suitcase", "trolley", "cabin bag", "travel", "bag"],
     "blurb": "TSA lock, 360° wheels, cabin-size"},
    {"id": "merch_speaker", "title": "Portable Bluetooth Speaker", "brand": "JBL",
     "points": 7560, "value_inr": 1890, "icon": "🔊", "popular": True, "category": "audio",
     "keywords": ["speaker", "bluetooth", "audio", "music", "portable", "electronics"],
     "blurb": "Waterproof, 12-hour playtime"},
    {"id": "merch_bottle", "title": "Insulated Steel Water Bottle 1L", "brand": "Milton",
     "points": 3350, "value_inr": 840, "icon": "🍶", "popular": False, "category": "kitchen",
     "keywords": ["bottle", "water bottle", "flask", "thermos", "hydration"],
     "blurb": "24h cold / 12h hot, leak-proof"},
    {"id": "merch_backpack", "title": "Laptop Backpack 15.6\"", "brand": "Wildcraft",
     "points": 6230, "value_inr": 1560, "icon": "🎒", "popular": False, "category": "travel",
     "keywords": ["backpack", "bag", "laptop bag", "office", "college", "travel"],
     "blurb": "Padded laptop sleeve, rain cover"},
    {"id": "merch_dinner_set", "title": "18-Piece Opalware Dinner Set", "brand": "Larah by Borosil",
     "points": 8770, "value_inr": 2190, "icon": "🍽️", "popular": False, "category": "kitchen",
     "keywords": ["dinner set", "plates", "crockery", "dining", "kitchen", "home"],
     "blurb": "Chip-resistant, microwave-safe"},
]

# Cheapest catalogue item — the floor used for the low-balance heads-up.
MIN_POINTS: int = min(p["points"] for p in PRODUCTS)

# Shelf words the user actually says, mapped to a product category. Lets a
# shelf-level ask ("something for my kitchen") return the whole shelf, and lets
# a one-product ask ("earbuds") widen to its siblings instead of dead-ending on
# a single card. Kept deliberately narrow — a word here must not plausibly mean
# something else in a rewards chat ("home" would collide with "flight home").
CATEGORY_SYNONYMS: dict[str, list[str]] = {
    "kitchen":  ["kitchen", "cookware", "utensil", "utensils", "crockery", "chef",
                 "cooking", "bake", "baking", "dining"],
    "audio":    ["audio", "music", "sound", "listening", "headphone", "headphones",
                 "earphone", "earphones", "earbud", "earbuds", "speaker"],
    "wearable": ["wearable", "smartwatch", "fitness", "tracker", "workout"],
    "travel":   ["travel", "trip", "luggage", "suitcase", "packing", "vacation", "holiday"],
    "wellness": ["wellness", "self care", "selfcare", "relax", "recovery", "spa"],
    "home":     ["homeware", "household", "laundry", "garment"],
}


def search(query: str, limit: int = 6) -> list[dict]:
    """Keyword-match the catalogue, then widen to the matched shelves.

    Two passes, so a narrow ask still returns a real shelf instead of one card:
      1. exact keyword/token hits, scored and ranked (these always lead);
      2. same-category siblings fill the remaining slots — a search for
         "earbuds" also surfaces headphones and a speaker.

    Deterministic throughout: matched tokens, then popularity, then price
    (cheapest first, so affordable options lead).
    """
    q = (query or "").lower().strip()
    if not q:
        return []
    tokens = [t for t in q.replace(",", " ").split() if len(t) > 2]
    scored: list[tuple[int, dict]] = []
    for p in PRODUCTS:
        haystack = " ".join([p["title"].lower(), p["brand"].lower(), *p["keywords"]])
        score = 0
        for kw in p["keywords"]:
            # Word-boundary: kw "back" must not hit a "backpack" query.
            if re.search(rf"\b{re.escape(kw)}\b", q):
                score += 3 if " " in kw else 2  # phrase match beats single word
        # Word-boundary token match: "air" must not hit the brand "Conair".
        score += sum(1 for t in tokens if re.search(rf"\b{re.escape(t)}", haystack))
        if score > 0:
            scored.append((score, p))
    scored.sort(key=lambda sp: (-sp[0], not sp[1]["popular"], sp[1]["points"]))
    hits = [p for _, p in scored]

    # Shelves to widen into: ones the user named outright, plus the shelves the
    # strongest hits landed in. Capped at the top 3 hits so a broad query
    # doesn't drag in every category.
    wanted: list[str] = [
        cat for cat, words in CATEGORY_SYNONYMS.items()
        if any(re.search(rf"\b{re.escape(w)}\b", q) for w in words)
    ]
    for p in hits[:3]:
        if p["category"] not in wanted:
            wanted.append(p["category"])

    seen = {p["id"] for p in hits}
    siblings = [p for p in PRODUCTS if p["category"] in wanted and p["id"] not in seen]
    siblings.sort(key=lambda p: (not p["popular"], p["points"]))
    return (hits + siblings)[:limit]


def popular(limit: int = 3) -> list[dict]:
    """Bestsellers to surface when a search misses — keeps the catalogue in
    front of the user instead of dead-ending."""
    best = [p for p in PRODUCTS if p["popular"]]
    best.sort(key=lambda p: p["points"])
    return best[:limit]


# Products the catalogue does NOT stock, mapped to the shelf they belong to. A
# miss on one of these is still informative: we don't carry a microwave, but the
# kitchen shelf is the honest, useful thing to show instead of global bestsellers.
_ABSENT_TO_SHELF: dict[str, list[str]] = {
    "kitchen":  ["cooker", "microwave", "oven", "toaster", "kettle", "cooktop",
                 "induction", "dishwasher", "refrigerator", "fridge"],
    "home":     ["washing machine", "vacuum cleaner", "geyser", "purifier",
                 "air conditioner"],
    "audio":    ["airpod", "soundbar"],
    "wearable": ["fitness band", "smart band"],
}


def shelf_for(query: str) -> str | None:
    """The shelf a missed query most likely belongs to, or None.

    Checks the words we know we don't stock first (a "microwave" ask is squarely
    kitchen), then the general shelf synonyms. Used to make a catalogue miss
    land on the right shelf instead of unrelated bestsellers.
    """
    q = (query or "").lower().strip()
    if not q:
        return None
    for shelf, words in _ABSENT_TO_SHELF.items():
        if any(re.search(rf"\b{re.escape(w)}\b", q) for w in words):
            return shelf
    for shelf, words in CATEGORY_SYNONYMS.items():
        if any(re.search(rf"\b{re.escape(w)}\b", q) for w in words):
            return shelf
    return None


def shelf(category: str, limit: int = 3) -> list[dict]:
    """Everything on one shelf, affordable-friendly order (popular, then cheapest)."""
    items = [p for p in PRODUCTS if p["category"] == category]
    items.sort(key=lambda p: (not p["popular"], p["points"]))
    return items[:limit]
