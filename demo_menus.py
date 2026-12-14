"""Private demo menus for business outreach (/demo/<slug>).

Each demo shows a few items from a shop's public menu, rebuilt from our
nutrition data so the owner can add or remove ingredients and see the
numbers change. Gram amounts are our estimates from typical portions,
not the shop's recipe; the page says so.

Ingredient names must match nutrition_facts rows exactly. An ingredient
missing from the database is shown on the page as "not in our data yet"
and left out of the totals.
"""

from __future__ import annotations

# Extra ingredients an owner can add to any item, if they exist in the data.
ADD_ONS = (
    "chia seed",
    "flax seeds",
    "hemp seeds",
    "pumpkin seeds",
    "almonds",
    "walnuts",
    "peanut butter",
    "almond butter",
    "greek yogurt",
    "avocado",
    "spinach",
    "kale",
    "banana",
    "blueberries",
    "strawberries",
    "oats",
    "honey",
    "olive oil",
    "chicken breast",
    "quinoa",
)

# Display names for lookup names that read badly as written.
DISPLAY_NAMES = {
    "whole wheat tortilla": "Whole wheat tortilla",
    "greek yogurt": "Greek yogurt",
    "chicken breast": "Grilled chicken breast",
    "brown rice": "Brown rice",
    "bell peppers": "Bell pepper",
    "tomatoes": "Tomato",
    "oats": "Rolled oats",
    "chia seed": "Chia seeds",
    "bread": "Sourdough bread",
    "egg": "Hard-boiled egg",
    "acai berry": "Açaí",
    "whey protein": "Whey protein",
    "cherry tomatoes": "Cherry tomatoes",
}

DEMOS = {
    "clean-eatz": {
        "business": "Clean Eatz",
        "place": "Salt Lake City",
        "menu_source": "the Clean Eatz menu as listed publicly online",
        # A YouTube, Vimeo or .mp4 link; the poster is shown before it plays.
        "video_url": "/static/video/clean-eatz-walkthrough-v2.mp4",
        "video_poster": "/static/video/clean-eatz-walkthrough-poster.jpg",
        "items": [
            {
                "name": "Grilled Chicken Bowl",
                "kind": "Bowl",
                "note": "Sauce not included.",
                "ingredients": [
                    ("chicken breast", 120),
                    ("brown rice", 150),
                    ("broccoli", 70),
                    ("bell peppers", 40),
                    ("olive oil", 5),
                ],
            },
            {
                "name": "Veggie Bowl",
                "kind": "Bowl",
                "note": "Lemon-tahini drizzle not included.",
                "ingredients": [
                    ("quinoa", 150),
                    ("sweet potato", 90),
                    ("broccoli", 60),
                    ("bell peppers", 40),
                    ("hummus", 40),
                ],
            },
            {
                "name": "Veggie Wrap",
                "kind": "Wrap",
                "note": "",
                "ingredients": [
                    ("whole wheat tortilla", 60),
                    ("hummus", 40),
                    ("spinach", 25),
                    ("cucumber", 40),
                    ("tomatoes", 40),
                    ("bell peppers", 30),
                ],
            },
            {
                "name": "Tropical Greens Smoothie",
                "kind": "Smoothie",
                "note": "16 oz.",
                "ingredients": [
                    ("spinach", 30),
                    ("mango", 120),
                    ("pineapple", 100),
                    ("banana", 100),
                    ("almond milk", 180),
                ],
            },
            {
                "name": "Berry Blast Smoothie",
                "kind": "Smoothie",
                "note": "16 oz.",
                "ingredients": [
                    ("strawberries", 100),
                    ("blueberries", 80),
                    ("raspberries", 60),
                    ("greek yogurt", 150),
                    ("honey", 15),
                ],
            },
            {
                "name": "Overnight Oats",
                "kind": "Breakfast",
                "note": "",
                "ingredients": [
                    ("oats", 50),
                    ("almond milk", 150),
                    ("chia seed", 12),
                    ("honey", 10),
                    ("blueberries", 50),
                    ("strawberries", 50),
                ],
            },
        ],
    },
    "honest-eatery": {
        "business": "Honest Eatery",
        "place": "Salt Lake City",
        "menu_source": "the Honest Eatery menu as listed publicly online",
        "video_url": "/static/video/honest-eatery-walkthrough.mp4",
        "video_poster": "/static/video/honest-eatery-walkthrough-poster.jpg",
        # Toppings that fit a bowl and toast shop.
        "add_ons": (
            "chia seed",
            "hemp seeds",
            "flax seeds",
            "pumpkin seeds",
            "almonds",
            "peanut butter",
            "almond butter",
            "whey protein",
            "greek yogurt",
            "banana",
            "strawberries",
            "blueberries",
            "avocado",
            "egg",
            "honey",
            "oats",
        ),
        "items": [
            {
                "name": "Build Your Own Açaí Bowl",
                "kind": "Açaí bowl",
                "note": "One sample build. Customers pick their own toppings.",
                "ingredients": [
                    ("acai berry", 100),
                    ("banana", 60),
                    ("strawberries", 50),
                    ("blueberries", 30),
                    ("hemp seeds", 10),
                    ("honey", 10),
                ],
            },
            {
                "name": "Generous Shake",
                "kind": "Protein shake",
                "note": "Chocolate whey counted as plain whey.",
                "ingredients": [
                    ("almond milk", 240),
                    ("strawberries", 60),
                    ("raspberries", 40),
                    ("peanut butter", 16),
                    ("banana", 100),
                    ("whey protein", 30),
                ],
            },
            {
                "name": "Excellence Toast",
                "kind": "Power toast",
                "note": "",
                "ingredients": [
                    ("bread", 70),
                    ("avocado", 60),
                    ("egg", 50),
                    ("arugula", 10),
                    ("cherry tomatoes", 40),
                    ("olive oil", 5),
                ],
            },
            {
                "name": "Selfless Shake",
                "kind": "Protein shake",
                "note": "",
                "ingredients": [
                    ("almond milk", 240),
                    ("avocado", 40),
                    ("banana", 100),
                    ("almond butter", 16),
                    ("oats", 20),
                    ("cinnamon", 1),
                    ("whey protein", 30),
                ],
            },
            {
                "name": "Natural Toast",
                "kind": "Power toast",
                "note": "",
                "ingredients": [
                    ("bread", 70),
                    ("hummus", 40),
                    ("avocado", 50),
                    ("arugula", 10),
                    ("olive oil", 5),
                ],
            },
            {
                "name": "Positive Toast",
                "kind": "Power toast",
                "note": "Chocolate drizzle not included.",
                "ingredients": [
                    ("bread", 70),
                    ("peanut butter", 20),
                    ("banana", 60),
                    ("strawberries", 40),
                    ("almonds", 10),
                ],
            },
        ],
    },
}


def get_demo(slug):
    return DEMOS.get(str(slug or "").strip().lower())


def display_name(lookup_name):
    name = DISPLAY_NAMES.get(lookup_name)
    if name:
        return name
    return lookup_name[:1].upper() + lookup_name[1:]


def add_ons_for(demo):
    """The add-on list for one demo: its own list if it has one."""
    return tuple(demo.get("add_ons") or ADD_ONS)


def all_lookup_names(demo):
    names = []
    for item in demo["items"]:
        for lookup_name, _grams in item["ingredients"]:
            if lookup_name not in names:
                names.append(lookup_name)
    for lookup_name in add_ons_for(demo):
        if lookup_name not in names:
            names.append(lookup_name)
    return names
