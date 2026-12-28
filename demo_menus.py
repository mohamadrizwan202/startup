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
    "protein-foundry": {
        "business": "Protein Foundry",
        "place": "Salt Lake City",
        "menu_source": "the Protein Foundry menu on its website",
        "video_url": "/static/video/protein-foundry-story.mp4",
        "video_poster": "/static/video/protein-foundry-story-poster.jpg",
        "display_names": {
            "bread": "Sprouted wheat bread",
            "whey protein": "Whey protein",
            "greek yogurt": "Greek yogurt",
        },
        # Their own mix-ins list, limited to what we can count.
        "add_ons": (
            "whey protein",
            "peanut butter",
            "almond butter",
            "hemp seeds",
            "chia seed",
            "flax seeds",
            "pumpkin seeds",
            "almonds",
            "oats",
            "banana",
            "blueberries",
            "strawberries",
            "avocado",
            "spinach",
            "kale",
        ),
        "items": [
            {
                "name": "PB Edge Shakeout",
                "kind": "Protein shake",
                "note": "Customer favorite. Chocolate whey counted as plain whey.",
                "ingredients": [
                    ("almond milk", 240),
                    ("banana", 100),
                    ("strawberries", 50),
                    ("blueberries", 50),
                    ("peanut butter", 16),
                    ("whey protein", 30),
                ],
            },
            {
                "name": "Rio Açaí Bowl",
                "kind": "Açaí bowl",
                "note": "Customer favorite. Regular size, blend and toppings together.",
                "ingredients": [
                    ("acai berry", 100),
                    ("strawberries", 70),
                    ("blueberries", 50),
                    ("banana", 100),
                    ("almond milk", 60),
                    ("granola", 40),
                ],
            },
            {
                "name": "Zeus Greek Yogurt Bowl",
                "kind": "Greek yogurt bowl",
                "note": "Cacao nibs not counted yet.",
                "ingredients": [
                    ("greek yogurt", 200),
                    ("peanut butter", 16),
                    ("strawberries", 60),
                    ("almonds", 10),
                ],
            },
            {
                "name": "Elevate Shakeout",
                "kind": "Protein shake",
                "note": "Customer favorite.",
                "ingredients": [
                    ("almond milk", 240),
                    ("spinach", 30),
                    ("oats", 30),
                    ("banana", 100),
                    ("peanut butter", 16),
                    ("whey protein", 30),
                ],
            },
            {
                "name": "Snickerdoodle Shakeout",
                "kind": "Protein shake",
                "note": "Customer favorite.",
                "ingredients": [
                    ("almond milk", 240),
                    ("oats", 30),
                    ("almond butter", 16),
                    ("banana", 100),
                    ("avocado", 40),
                    ("cinnamon", 1),
                    ("whey protein", 30),
                ],
            },
            {
                "name": "Cali Toast",
                "kind": "Gourmet toast",
                "note": "Customer favorite.",
                "ingredients": [
                    ("bread", 70),
                    ("cottage cheese", 60),
                    ("avocado", 50),
                    ("pumpkin seeds", 8),
                    ("olive oil", 5),
                ],
            },
        ],
    },
    "vessel-kitchen": {
        "business": "Vessel Kitchen",
        "place": "Salt Lake City",
        "menu_source": "the Vessel Kitchen menu as listed publicly online",
        "video_url": "/static/video/vessel-kitchen-story.mp4",
        "video_poster": "/static/video/vessel-kitchen-story-poster.jpg",
        "display_names": {
            "chicken breast": "Roasted chicken breast",
            "sweet potato": "Sweet potato hash",
            "brown rice": "Rice",
            "spinach": "Greens",
        },
        "add_ons": (
            "chicken breast",
            "avocado",
            "hummus",
            "quinoa",
            "sweet potato",
            "broccoli",
            "pumpkin seeds",
            "walnuts",
            "greek yogurt",
            "egg",
        ),
        "items": [
            {
                "name": "Custom Protein Plate",
                "kind": "Build your own",
                "note": "One sample build: chicken, sweet potato hash and broccoli. Sauce not counted.",
                "ingredients": [
                    ("chicken breast", 140),
                    ("sweet potato", 150),
                    ("broccoli", 120),
                    ("olive oil", 12),
                ],
            },
            {
                "name": "Chicken & Grains",
                "kind": "Signature bowl",
                "note": "Coconut rice counted as plain rice. Sauces not counted.",
                "ingredients": [
                    ("chicken breast", 150),
                    ("quinoa", 90),
                    ("brown rice", 90),
                    ("mango", 50),
                    ("olive oil", 5),
                ],
            },
            {
                "name": "Custom Protein Salad",
                "kind": "Build your own",
                "note": "One sample build. Dressing counted as olive oil.",
                "ingredients": [
                    ("spinach", 60),
                    ("chicken breast", 120),
                    ("avocado", 50),
                    ("cucumber", 40),
                    ("tomatoes", 40),
                    ("olive oil", 10),
                ],
            },
            {
                "name": "Custom Sides Plate",
                "kind": "Build your own",
                "note": "One sample build: lemony quinoa, broccoli and hummus.",
                "ingredients": [
                    ("quinoa", 130),
                    ("broccoli", 120),
                    ("hummus", 60),
                    ("olive oil", 5),
                ],
            },
            {
                "name": "Smashed Avocado",
                "kind": "Side",
                "note": "",
                "ingredients": [
                    ("avocado", 120),
                    ("olive oil", 5),
                ],
            },
        ],
    },
    "aubergine-kitchen": {
        "business": "Aubergine Kitchen",
        "place": "Salt Lake City",
        "menu_source": "the Aubergine Kitchen menu on its website",
        "video_url": "/static/video/aubergine-kitchen-story.mp4",
        "video_poster": "/static/video/aubergine-kitchen-story-poster.jpg",
        "display_names": {
            "chicken breast": "Roasted chicken",
            "brown rice": "Rice",
            "spinach": "Greens",
            "egg": "Pasture-raised egg",
            "cherry tomatoes": "Grape tomatoes",
            "granola": "Housemade granola",
        },
        "add_ons": (
            "chicken breast",
            "egg",
            "avocado",
            "quinoa",
            "sweet potato",
            "kale",
            "pumpkin seeds",
            "almonds",
            "chia seed",
            "hemp seeds",
            "peanut butter",
            "almond butter",
            "whey protein",
            "granola",
            "banana",
            "strawberries",
            "blueberries",
        ),
        # Gram amounts are set so protein lands near what their menu lists.
        "items": [
            {
                "name": "Double Protein Bowl",
                "kind": "Bowl",
                "note": "Your menu: 59 g protein. Almond wild rice counted as rice. Brussels sprouts, carrot salad and spicy cashew dressing not counted yet.",
                "ingredients": [
                    ("chicken breast", 165),
                    ("brown rice", 120),
                    ("kale", 40),
                    ("mango", 40),
                    ("pumpkin seeds", 10),
                ],
            },
            {
                "name": "Chicken Harvest Bowl",
                "kind": "Bowl",
                "note": "Your menu: 35 g protein. Almond wild rice counted as rice. Cauliflower and dressings not counted yet.",
                "ingredients": [
                    ("chicken breast", 90),
                    ("brown rice", 120),
                    ("kale", 40),
                    ("broccoli", 50),
                    ("sweet potato", 60),
                ],
            },
            {
                "name": "Rio Bowl",
                "kind": "Bowl",
                "note": "Your menu: 35 g protein. Turmeric rice counted as rice. Black beans and cashew dressing not counted yet.",
                "ingredients": [
                    ("chicken breast", 90),
                    ("brown rice", 130),
                    ("kale", 30),
                    ("avocado", 50),
                ],
            },
            {
                "name": "Protein Avocado Crisp",
                "kind": "Salad",
                "note": "Your menu: 38 g protein. Parmesan crisp, red onion and dressing not counted yet.",
                "ingredients": [
                    ("chicken breast", 85),
                    ("egg", 50),
                    ("spinach", 40),
                    ("kale", 20),
                    ("avocado", 50),
                    ("cherry tomatoes", 40),
                ],
            },
            {
                "name": "Very Berry Salad",
                "kind": "Salad",
                "note": "Your menu: 31 g protein. Goat cheese and dressing not counted yet.",
                "ingredients": [
                    ("chicken breast", 80),
                    ("quinoa", 80),
                    ("spinach", 50),
                    ("strawberries", 50),
                    ("blueberries", 30),
                ],
            },
            {
                "name": "Peanut Butter Bomb",
                "kind": "Superfood smoothie",
                "note": "Your menu: 46 g protein. Cocoa, maca and cocoa sauce not counted yet.",
                "ingredients": [
                    ("almond milk", 240),
                    ("banana", 100),
                    ("whey protein", 50),
                    ("peanut butter", 16),
                ],
            },
            {
                "name": "Sunrise Açaí",
                "kind": "Açaí bowl",
                "note": "Your menu: 18 g protein. Blend and toppings together. Dates and monk fruit not counted yet.",
                "ingredients": [
                    ("acai berry", 100),
                    ("banana", 100),
                    ("mango", 40),
                    ("peanut butter", 32),
                    ("strawberries", 40),
                    ("blueberries", 30),
                    ("chia seed", 8),
                    ("granola", 50),
                ],
            },
            {
                "name": "Brazilian Açaí",
                "kind": "Açaí bowl",
                "note": "Your menu: 9 g protein. Blend and toppings together. Dates, monk fruit and coconut flakes not counted yet.",
                "ingredients": [
                    ("acai berry", 100),
                    ("banana", 110),
                    ("strawberries", 50),
                    ("blueberries", 40),
                    ("granola", 40),
                ],
            },
        ],
    },
    "rio-acai": {
        "business": "Rio Açaí",
        "place": "Utah",
        "menu_source": "the Rio Açaí Tried and True menu on its website",
        "video_url": "/static/video/rio-acai-story.mp4",
        "video_poster": "/static/video/rio-acai-story-poster.jpg",
        "display_names": {
            "acai berry": "Açaí",
            "whey protein": "Protein powder",
            "flax seeds": "Flax seed",
        },
        # Toppings a build-your-own açaí shop offers, limited to what we can count.
        "add_ons": (
            "granola",
            "banana",
            "strawberries",
            "blueberries",
            "mango",
            "pineapple",
            "peanut butter",
            "almond butter",
            "almonds",
            "chia seed",
            "flax seeds",
            "hemp seeds",
            "honey",
            "whey protein",
        ),
        # Small size. Açaí is counted as unsweetened pulp.
        "items": [
            {
                "name": "Floripa Flex",
                "kind": "Protein bowl",
                "note": "Small. Base: peanut butter, açaí and protein powder. Cacao nibs not counted yet.",
                "ingredients": [
                    ("acai berry", 150),
                    ("peanut butter", 32),
                    ("whey protein", 30),
                    ("granola", 35),
                    ("banana", 50),
                    ("blueberries", 30),
                    ("chia seed", 6),
                ],
            },
            {
                "name": "Rio",
                "kind": "Tried and True bowl",
                "note": "Small. Açaí counted as unsweetened pulp. Sweetened condensed milk and dragonfruit powder not counted yet.",
                "ingredients": [
                    ("acai berry", 180),
                    ("granola", 35),
                    ("banana", 50),
                    ("strawberries", 45),
                ],
            },
            {
                "name": "Amazonia",
                "kind": "Tried and True bowl",
                "note": "Small, protein base: açaí, peanut butter and protein powder. Cacao nibs not counted yet.",
                "ingredients": [
                    ("acai berry", 150),
                    ("peanut butter", 32),
                    ("whey protein", 30),
                    ("almonds", 10),
                    ("strawberries", 40),
                    ("blueberries", 30),
                ],
            },
            {
                "name": "Sol",
                "kind": "Tried and True bowl",
                "note": "Small. Base: strawberry and açaí. Sliced coconut not counted yet.",
                "ingredients": [
                    ("acai berry", 120),
                    ("strawberries", 100),
                    ("granola", 35),
                    ("banana", 50),
                    ("honey", 10),
                ],
            },
            {
                "name": "Ipanema",
                "kind": "Tried and True bowl",
                "note": "Small. Base: mango. Kiwi not counted yet.",
                "ingredients": [
                    ("mango", 180),
                    ("granola", 35),
                    ("strawberries", 40),
                    ("flax seeds", 6),
                    ("honey", 10),
                ],
            },
        ],
    },
}


def get_demo(slug):
    return DEMOS.get(str(slug or "").strip().lower())


def display_name(lookup_name, demo=None):
    """Customer-facing name. A demo can override names for its own menu."""
    if demo:
        own = (demo.get("display_names") or {}).get(lookup_name)
        if own:
            return own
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
