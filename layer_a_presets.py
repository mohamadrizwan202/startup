"""Recipes for the no-cook Layer A types: chia pudding, smoothie bowl,
salad jar and wrap.

Plain data so the recipe list is easy to review: each entry is
(display name, [(nutrition lookup name, grams), ...]). food_format_recipes
turns these into presets, scales them to the meal time and adds the method.

Rules followed (same as the oats, bowl and bites recipes):
- Names describe ingredients only, never health claims.
- No added sugar, no cooking. Beans and chickpeas are canned and drained.
- Ingredient order is the making order: liquid first for chia pudding,
  blend items then toppings for smoothie bowls, dressing at the bottom
  for salad jars, tortilla then spread for wraps.
- Public goals have two recipes (a, b); saved account goals have one,
  built around that goal's smoothie ingredient pool.
- Prenatal recipes avoid tuna and keep cheese to pasteurized feta.
"""

CHIA_PUDDING = "chia-pudding"
SMOOTHIE_BOWL = "smoothie-bowl"
SALAD_JAR = "salad-jar"
WRAP = "wrap"

LAYER_A_FORMATS = (CHIA_PUDDING, SMOOTHIE_BOWL, SALAD_JAR, WRAP)

# Meal times each type is offered at, with the target weight in grams.
# Wraps are one tortilla each, so they are never rescaled ("as written").
AS_WRITTEN = "as-written"

TIMING_WEIGHTS = {
    CHIA_PUDDING: {
        "breakfast": 260.0,
        "morning-snack": 160.0,
        "afternoon-snack": 160.0,
        "bedtime": 160.0,
    },
    SMOOTHIE_BOWL: {
        "breakfast": 340.0,
        "morning-snack": 220.0,
        "afternoon-snack": 220.0,
    },
    SALAD_JAR: {
        "lunch": 380.0,
        "afternoon-snack": 200.0,
        "dinner": 380.0,
    },
    WRAP: {
        "breakfast": AS_WRITTEN,
        "lunch": AS_WRITTEN,
        "dinner": AS_WRITTEN,
    },
}

METHODS = {
    CHIA_PUDDING: (
        "Stir the chia seeds into the liquid, wait 5 minutes and stir again "
        "so no clumps form. Cover and refrigerate at least 4 hours or "
        "overnight. Add the fruit and nuts on top before eating."
    ),
    SMOOTHIE_BOWL: (
        "Blend the fruit with the yogurt and the liquid until thick and "
        "smooth; frozen fruit makes it spoonable. Pour into a bowl and add "
        "the nuts and seeds on top."
    ),
    SALAD_JAR: (
        "Layer in a jar from the bottom up: the olive oil and lime juice, "
        "then the beans or protein, the crunchy vegetables and fruit, and "
        "the leaves on top. Seal and refrigerate; eat within 2 days. Shake "
        "into a bowl just before eating."
    ),
    WRAP: (
        "Lay the tortilla flat and spread the first filling over it. Add the "
        "rest in a line down the middle, fold in the sides, roll up tightly "
        "and cut in half. Wrap in foil to take with you."
    ),
}

# Prep for canned items goes in the method, not the ingredient name, so a
# shopping list built from ingredient names shows only what to buy.
# Amounts are drained weights (what the nutrition values describe).
PREP_LINES = (
    (("canned chickpeas", "canned black beans", "canned kidney beans"),
     "Drain and rinse the beans."),
    (("canned tuna",), "Drain the tuna."),
)


def prep_line(lookup_names):
    """One short prep sentence for the canned items a recipe uses, or ''."""
    names = set(lookup_names)
    return " ".join(line for items, line in PREP_LINES if names & set(items))


NOUNS = {
    CHIA_PUDDING: "Chia Pudding",
    SMOOTHIE_BOWL: "Smoothie Bowl",
    SALAD_JAR: "Salad Jar",
    WRAP: "Wrap",
}

# Display names for ingredients the older types do not use yet.
DISPLAY_NAMES = {
    "skyr": "Plain Skyr",
    "lime juice": "Lime Juice",
    "olive oil": "Extra Virgin Olive Oil",
    "canned chickpeas": "Canned Chickpeas",
    "canned black beans": "Canned Black Beans",
    "canned kidney beans": "Canned Kidney Beans",
    "canned tuna": "Canned Light Tuna (in water)",
    "edamame": "Shelled Edamame (thawed)",
    "tofu": "Tofu",
    "feta cheese": "Feta Cheese",
    "cottage cheese": "Cottage Cheese",
    "hummus": "Hummus",
    "whole wheat tortilla": "Whole Wheat Tortilla (large)",
    "cucumber": "Cucumber",
    "tomatoes": "Tomatoes",
    "bell peppers": "Bell Pepper",
    "carrots": "Carrot, grated",
    "cabbage": "Cabbage, shredded",
    "celery": "Celery",
    "spinach": "Baby Spinach",
    "kale": "Kale, chopped",
    "romaine lettuce": "Romaine Lettuce",
    "arugula": "Arugula",
    "beets": "Raw Beet, grated",
    "avocado": "Avocado",
}

# Names that read better here than the oats/bites wording ("Apple, Grated").
NAME_OVERRIDES = {
    "apple": "Apple",
}

# ── Public goals: two recipes each ─────────────────────────────────────────

PUBLIC = {
    CHIA_PUDDING: {
        ("energy-stamina", "a"): ("Banana Peanut Butter Chia Pudding", [
            ("oat milk", 160), ("chia seed", 30), ("banana", 70),
            ("peanut butter", 12),
        ]),
        ("energy-stamina", "b"): ("Mango Coconut Chia Pudding", [
            ("coconut milk", 150), ("chia seed", 30), ("mango", 80),
            ("almonds", 10), ("hemp seeds", 8),
        ]),
        ("gut-health", "a"): ("Kefir Raspberry Chia Pudding", [
            ("kefir", 170), ("chia seed", 30), ("raspberry", 70),
            ("flax seeds", 8),
        ]),
        ("gut-health", "b"): ("Kiwi Yogurt Chia Pudding", [
            ("milk", 120), ("greek yogurt", 60), ("chia seed", 28),
            ("kiwi", 70),
        ]),
        ("brain-focus", "a"): ("Blueberry Walnut Chia Pudding", [
            ("almond milk", 160), ("chia seed", 30), ("blueberry", 70),
            ("walnuts", 12),
        ]),
        ("brain-focus", "b"): ("Blackberry Almond Chia Pudding", [
            ("almond milk", 160), ("chia seed", 30), ("blackberry", 70),
            ("almonds", 12),
        ]),
        ("skin-glow", "a"): ("Mango Pumpkin Seed Chia Pudding", [
            ("oat milk", 160), ("chia seed", 30), ("mango", 70),
            ("pumpkin seeds", 10),
        ]),
        ("skin-glow", "b"): ("Strawberry Kiwi Chia Pudding", [
            ("soy milk", 150), ("chia seed", 30), ("strawberry", 50),
            ("kiwi", 40), ("hemp seeds", 6),
        ]),
        ("heart-support", "a"): ("Mixed Berry Walnut Chia Pudding", [
            ("oat milk", 160), ("chia seed", 28), ("blueberry", 40),
            ("raspberry", 40), ("walnuts", 10),
        ]),
        ("heart-support", "b"): ("Apple Cinnamon Chia Pudding", [
            ("soy milk", 160), ("chia seed", 30), ("apple", 70),
            ("walnuts", 8), ("cinnamon", 1),
        ]),
        ("muscle-health", "a"): ("Strawberry Yogurt Hemp Chia Pudding", [
            ("milk", 120), ("greek yogurt", 100), ("chia seed", 25),
            ("strawberry", 60), ("hemp seeds", 8),
        ]),
        ("muscle-health", "b"): ("Banana Skyr Chia Pudding", [
            ("soy milk", 130), ("skyr", 100), ("chia seed", 25),
            ("banana", 50), ("peanut butter", 8),
        ]),
    },
    SMOOTHIE_BOWL: {
        ("energy-stamina", "a"): ("Banana Peanut Butter Oat Smoothie Bowl", [
            ("banana", 120), ("greek yogurt", 80), ("milk", 60),
            ("oats", 20), ("peanut butter", 12),
        ]),
        ("energy-stamina", "b"): ("Mango Pineapple Smoothie Bowl", [
            ("mango", 100), ("pineapple", 70), ("greek yogurt", 80),
            ("oat milk", 50), ("pumpkin seeds", 10), ("chia seed", 6),
        ]),
        ("gut-health", "a"): ("Kefir Berry Smoothie Bowl", [
            ("strawberry", 80), ("raspberry", 60), ("banana", 40),
            ("kefir", 90), ("greek yogurt", 50), ("flax seeds", 8),
        ]),
        ("gut-health", "b"): ("Kiwi Banana Yogurt Smoothie Bowl", [
            ("banana", 90), ("kiwi", 70), ("greek yogurt", 100),
            ("chia seed", 8),
        ]),
        ("brain-focus", "a"): ("Blueberry Walnut Smoothie Bowl", [
            ("blueberry", 110), ("banana", 60), ("greek yogurt", 80),
            ("almond milk", 50), ("walnuts", 12),
        ]),
        ("brain-focus", "b"): ("Blackberry Almond Smoothie Bowl", [
            ("blackberry", 90), ("banana", 70), ("greek yogurt", 80),
            ("almond milk", 50), ("almonds", 12),
        ]),
        ("skin-glow", "a"): ("Mango Papaya Smoothie Bowl", [
            ("mango", 100), ("papaya", 70), ("greek yogurt", 80),
            ("oat milk", 40), ("pumpkin seeds", 10),
        ]),
        ("skin-glow", "b"): ("Strawberry Kiwi Smoothie Bowl", [
            ("strawberry", 100), ("kiwi", 50), ("banana", 50),
            ("greek yogurt", 80), ("hemp seeds", 8),
        ]),
        ("heart-support", "a"): ("Mixed Berry Oat Smoothie Bowl", [
            ("blueberry", 70), ("raspberry", 60), ("banana", 60),
            ("oat milk", 60), ("oats", 15), ("walnuts", 10),
        ]),
        ("heart-support", "b"): ("Strawberry Pomegranate Smoothie Bowl", [
            ("strawberry", 80), ("blueberry", 50), ("greek yogurt", 70),
            ("almond milk", 50), ("pomegranate", 30), ("almonds", 10),
        ]),
        ("muscle-health", "a"): ("Strawberry Banana Skyr Smoothie Bowl", [
            ("strawberry", 80), ("banana", 70), ("skyr", 120),
            ("milk", 40), ("hemp seeds", 10),
        ]),
        ("muscle-health", "b"): ("Peanut Butter Banana Skyr Smoothie Bowl", [
            ("banana", 100), ("skyr", 120), ("soy milk", 50),
            ("peanut butter", 15), ("chia seed", 6),
        ]),
    },
    SALAD_JAR: {
        ("energy-stamina", "a"): ("Chickpea Mango Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned chickpeas", 90),
            ("bell peppers", 50), ("cucumber", 50), ("mango", 50),
            ("spinach", 30), ("pumpkin seeds", 10),
        ]),
        ("energy-stamina", "b"): ("Black Bean Pepper Salad Jar", [
            ("olive oil", 6), ("lime juice", 10),
            ("canned black beans", 90), ("bell peppers", 60),
            ("tomatoes", 60), ("romaine lettuce", 40),
            ("pumpkin seeds", 8),
        ]),
        ("gut-health", "a"): ("Chickpea Cabbage Apple Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned chickpeas", 80),
            ("cabbage", 60), ("carrots", 50), ("cucumber", 50),
            ("apple", 40), ("pumpkin seeds", 8),
        ]),
        ("gut-health", "b"): ("Edamame Kale Carrot Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("edamame", 80),
            ("carrots", 60), ("cabbage", 50), ("kale", 40),
            ("pumpkin seeds", 8),
        ]),
        ("brain-focus", "a"): ("Blueberry Walnut Spinach Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned chickpeas", 70),
            ("cucumber", 60), ("blueberry", 50), ("feta cheese", 25),
            ("spinach", 40), ("walnuts", 12),
        ]),
        ("brain-focus", "b"): ("Tuna Tomato Arugula Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned tuna", 80),
            ("tomatoes", 70), ("cucumber", 60), ("arugula", 30),
            ("walnuts", 8),
        ]),
        ("skin-glow", "a"): ("Carrot Orange Chickpea Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned chickpeas", 80),
            ("carrots", 60), ("orange", 60), ("spinach", 30),
            ("pumpkin seeds", 10),
        ]),
        ("skin-glow", "b"): ("Avocado Tomato Edamame Salad Jar", [
            ("olive oil", 6), ("lime juice", 10), ("edamame", 70),
            ("tomatoes", 70), ("cucumber", 60), ("avocado", 50),
            ("romaine lettuce", 30),
        ]),
        ("heart-support", "a"): ("Kidney Bean Pepper Walnut Salad Jar", [
            ("olive oil", 8), ("lime juice", 10),
            ("canned kidney beans", 80), ("tomatoes", 60),
            ("bell peppers", 50), ("romaine lettuce", 40), ("walnuts", 12),
        ]),
        ("heart-support", "b"): ("Chickpea Tomato Avocado Salad Jar", [
            ("olive oil", 6), ("lime juice", 10), ("canned chickpeas", 80),
            ("tomatoes", 70), ("cucumber", 50), ("avocado", 40),
            ("spinach", 30),
        ]),
        ("muscle-health", "a"): ("Tuna Chickpea Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned tuna", 80),
            ("canned chickpeas", 60), ("cucumber", 60), ("tomatoes", 50),
            ("romaine lettuce", 30),
        ]),
        ("muscle-health", "b"): ("Cottage Cheese Tomato Cucumber Salad Jar", [
            ("olive oil", 5), ("lime juice", 8), ("canned chickpeas", 50),
            ("cottage cheese", 110), ("tomatoes", 70), ("cucumber", 70),
            ("spinach", 30), ("pumpkin seeds", 10),
        ]),
    },
    WRAP: {
        ("energy-stamina", "a"): ("Peanut Butter Banana Wrap", [
            ("whole wheat tortilla", 60), ("peanut butter", 18),
            ("banana", 80), ("chia seed", 5), ("cinnamon", 1),
        ]),
        ("energy-stamina", "b"): ("Hummus Chickpea Veggie Wrap", [
            ("whole wheat tortilla", 60), ("hummus", 40),
            ("canned chickpeas", 50), ("bell peppers", 40),
            ("cucumber", 40), ("spinach", 20),
        ]),
        ("gut-health", "a"): ("Strawberry Yogurt Flax Wrap", [
            ("whole wheat tortilla", 60), ("greek yogurt", 50),
            ("strawberry", 70), ("banana", 30), ("flax seeds", 8),
        ]),
        ("gut-health", "b"): ("Hummus Cabbage Carrot Wrap", [
            ("whole wheat tortilla", 60), ("hummus", 45), ("cabbage", 50),
            ("carrots", 40), ("cucumber", 40), ("spinach", 15),
        ]),
        ("brain-focus", "a"): ("Tuna Spinach Wrap", [
            ("whole wheat tortilla", 60), ("greek yogurt", 25),
            ("canned tuna", 70), ("tomatoes", 40), ("cucumber", 30),
            ("spinach", 25),
        ]),
        ("brain-focus", "b"): ("Almond Butter Blueberry Wrap", [
            ("whole wheat tortilla", 60), ("almond butter", 16),
            ("blueberry", 60), ("banana", 40), ("walnuts", 8),
        ]),
        ("skin-glow", "a"): ("Avocado Tomato Chickpea Wrap", [
            ("whole wheat tortilla", 60), ("avocado", 50),
            ("canned chickpeas", 50), ("tomatoes", 50), ("spinach", 20),
            ("lime juice", 5),
        ]),
        ("skin-glow", "b"): ("Mango Black Bean Wrap", [
            ("whole wheat tortilla", 60), ("avocado", 30),
            ("canned black beans", 60), ("mango", 50),
            ("bell peppers", 40), ("lime juice", 5),
        ]),
        ("heart-support", "a"): ("Hummus Avocado Spinach Wrap", [
            ("whole wheat tortilla", 60), ("hummus", 35), ("avocado", 40),
            ("tomatoes", 50), ("cucumber", 40), ("spinach", 25),
        ]),
        ("heart-support", "b"): ("Peanut Butter Apple Oat Wrap", [
            ("whole wheat tortilla", 60), ("peanut butter", 15),
            ("apple", 70), ("oats", 10), ("cinnamon", 1),
        ]),
        ("muscle-health", "a"): ("Tuna Chickpea Wrap", [
            ("whole wheat tortilla", 60), ("greek yogurt", 30),
            ("canned tuna", 70), ("canned chickpeas", 40),
            ("cucumber", 30), ("romaine lettuce", 25),
        ]),
        ("muscle-health", "b"): ("Tofu Hummus Veggie Wrap", [
            ("whole wheat tortilla", 60), ("hummus", 30), ("tofu", 80),
            ("bell peppers", 40), ("carrots", 30), ("spinach", 20),
        ]),
    },
}

# ── Saved account goals: one recipe each ──────────────────────────────────

ACCOUNT = {
    CHIA_PUDDING: {
        "iron-support": ("Orange Pumpkin Seed Chia Pudding", [
            ("soy milk", 160), ("chia seed", 30), ("orange", 70),
            ("pumpkin seeds", 12),
        ]),
        "inflammation-support": ("Pineapple Ginger Chia Pudding", [
            ("coconut milk", 110), ("greek yogurt", 60), ("chia seed", 30),
            ("pineapple", 70),
            ("walnuts", 8), ("ginger", 2),
        ]),
        "circulation-support": ("Pomegranate Almond Chia Pudding", [
            ("almond milk", 160), ("chia seed", 30), ("pomegranate", 50),
            ("almonds", 10),
        ]),
        "blood-pressure-support": ("Banana Walnut Chia Pudding", [
            ("milk", 160), ("chia seed", 30), ("banana", 60),
            ("walnuts", 10),
        ]),
        "bone-strength": ("Strawberry Almond Yogurt Chia Pudding", [
            ("milk", 150), ("greek yogurt", 60), ("chia seed", 28),
            ("strawberry", 40), ("almonds", 12),
        ]),
        "cholesterol-support": ("Apple Flax Chia Pudding", [
            ("soy milk", 160), ("chia seed", 25), ("oats", 15),
            ("apple", 60), ("flax seeds", 8),
        ]),
        "oral-health": ("Kiwi Papaya Chia Pudding", [
            ("milk", 150), ("chia seed", 30), ("kiwi", 45),
            ("papaya", 45),
        ]),
        "blood-sugar-support": ("Raspberry Cinnamon Walnut Chia Pudding", [
            ("almond milk", 130), ("greek yogurt", 70), ("chia seed", 30),
            ("raspberry", 40), ("walnuts", 12), ("cinnamon", 2),
        ]),
        "vision-support": ("Mango Kiwi Chia Pudding", [
            ("oat milk", 150), ("chia seed", 30), ("mango", 50),
            ("kiwi", 40), ("walnuts", 8),
        ]),
        "immune-support": ("Orange Blueberry Chia Pudding", [
            ("soy milk", 150), ("chia seed", 30), ("orange", 50),
            ("blueberry", 40), ("almonds", 8),
        ]),
        "joint-mobility": ("Tart Cherry Walnut Chia Pudding", [
            ("almond milk", 150), ("chia seed", 30), ("tart cherries", 60),
            ("walnuts", 10),
        ]),
        "liver-support": ("Apple Pomegranate Chia Pudding", [
            ("soy milk", 150), ("chia seed", 30), ("apple", 50),
            ("pomegranate", 40), ("flax seeds", 6),
        ]),
        "prenatal-support": ("Banana Orange Yogurt Chia Pudding", [
            ("milk", 140), ("greek yogurt", 60), ("chia seed", 25),
            ("banana", 40), ("orange", 40),
        ]),
        "stress-relief": ("Banana Cashew Chia Pudding", [
            ("oat milk", 160), ("chia seed", 30), ("banana", 60),
            ("cashews", 12),
        ]),
        "thyroid-support": ("Banana Almond Yogurt Chia Pudding", [
            ("milk", 140), ("greek yogurt", 70), ("chia seed", 25),
            ("banana", 50), ("almonds", 10),
        ]),
        "weight-balance": ("Apple Cinnamon Yogurt Chia Pudding", [
            ("flax milk", 140), ("greek yogurt", 80), ("chia seed", 25),
            ("apple", 60), ("cinnamon", 2),
        ]),
    },
    SMOOTHIE_BOWL: {
        "iron-support": ("Orange Mango Smoothie Bowl", [
            ("mango", 90), ("orange", 60), ("banana", 40),
            ("soy milk", 60), ("pumpkin seeds", 12),
        ]),
        "inflammation-support": ("Pineapple Ginger Smoothie Bowl", [
            ("pineapple", 100), ("mango", 60), ("greek yogurt", 80),
            ("flax milk", 40), ("ginger", 2), ("turmeric", 1),
            ("walnuts", 10),
        ]),
        "circulation-support": ("Pomegranate Blackberry Smoothie Bowl", [
            ("blackberry", 90), ("banana", 60), ("greek yogurt", 80),
            ("almond milk", 40), ("pomegranate", 30), ("almonds", 10),
        ]),
        "blood-pressure-support": ("Banana Orange Smoothie Bowl", [
            ("banana", 110), ("orange", 50), ("greek yogurt", 80),
            ("milk", 40), ("walnuts", 10),
        ]),
        "bone-strength": ("Strawberry Banana Almond Smoothie Bowl", [
            ("strawberry", 60), ("banana", 70), ("greek yogurt", 100),
            ("milk", 40), ("almonds", 12),
        ]),
        "cholesterol-support": ("Strawberry Oat Walnut Smoothie Bowl", [
            ("strawberry", 90), ("banana", 50), ("soy milk", 80),
            ("oats", 20), ("walnuts", 10), ("flax seeds", 6),
        ]),
        "oral-health": ("Pineapple Kiwi Yogurt Smoothie Bowl", [
            ("pineapple", 70), ("kiwi", 60), ("banana", 40),
            ("greek yogurt", 100), ("walnuts", 8),
        ]),
        "blood-sugar-support": ("Raspberry Cinnamon Yogurt Smoothie Bowl", [
            ("raspberry", 90), ("greek yogurt", 130), ("almond milk", 40),
            ("cinnamon", 2), ("walnuts", 12), ("chia seed", 8),
        ]),
        "vision-support": ("Mango Kiwi Smoothie Bowl", [
            ("mango", 100), ("kiwi", 50), ("greek yogurt", 80),
            ("oat milk", 40), ("walnuts", 10),
        ]),
        "immune-support": ("Blueberry Kiwi Orange Smoothie Bowl", [
            ("blueberry", 70), ("kiwi", 50), ("orange", 50),
            ("greek yogurt", 80), ("almonds", 10),
        ]),
        "joint-mobility": ("Tart Cherry Strawberry Smoothie Bowl", [
            ("tart cherries", 80), ("strawberry", 50), ("greek yogurt", 90),
            ("almond milk", 40), ("walnuts", 10),
        ]),
        "liver-support": ("Apple Kiwi Smoothie Bowl", [
            ("apple", 80), ("kiwi", 60), ("banana", 40),
            ("greek yogurt", 80), ("flax seeds", 8),
        ]),
        "prenatal-support": ("Banana Kiwi Yogurt Smoothie Bowl", [
            ("banana", 90), ("kiwi", 50), ("greek yogurt", 100),
            ("milk", 40), ("pumpkin seeds", 8),
        ]),
        "stress-relief": ("Banana Pomegranate Cashew Smoothie Bowl", [
            ("banana", 110), ("greek yogurt", 80), ("oat milk", 50),
            ("pomegranate", 30), ("cashews", 12),
        ]),
        "thyroid-support": ("Banana Almond Yogurt Smoothie Bowl", [
            ("banana", 100), ("greek yogurt", 110), ("milk", 40),
            ("almonds", 12),
        ]),
        "weight-balance": ("Apple Orange Yogurt Smoothie Bowl", [
            ("apple", 70), ("orange", 50), ("greek yogurt", 120),
            ("flax milk", 40), ("chia seed", 8),
        ]),
    },
    SALAD_JAR: {
        "iron-support": ("Chickpea Spinach Orange Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned chickpeas", 90),
            ("bell peppers", 40), ("orange", 60), ("spinach", 50),
            ("pumpkin seeds", 12),
        ]),
        "inflammation-support": ("Kale Blueberry Walnut Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned chickpeas", 70),
            ("carrots", 50), ("blueberry", 50), ("kale", 40),
            ("walnuts", 12),
        ]),
        "circulation-support": ("Beet Orange Arugula Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned chickpeas", 70),
            ("beets", 60), ("orange", 50), ("arugula", 30), ("walnuts", 10),
        ]),
        "blood-pressure-support": ("Kidney Bean Avocado Spinach Salad Jar", [
            ("olive oil", 6), ("lime juice", 10),
            ("canned kidney beans", 70), ("tomatoes", 60), ("avocado", 50),
            ("spinach", 40),
        ]),
        "bone-strength": ("Kale Feta Almond Salad Jar", [
            ("olive oil", 5), ("lime juice", 10), ("canned chickpeas", 70),
            ("cucumber", 70), ("feta cheese", 20), ("kale", 40),
            ("almonds", 8),
        ]),
        "cholesterol-support": ("Edamame Apple Walnut Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("edamame", 80),
            ("cabbage", 50), ("apple", 60), ("spinach", 30), ("walnuts", 10),
        ]),
        "oral-health": ("Carrot Cucumber Celery Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned chickpeas", 70),
            ("carrots", 60), ("cucumber", 60), ("celery", 40), ("walnuts", 8),
        ]),
        "blood-sugar-support": ("Chickpea Cucumber Feta Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned chickpeas", 80),
            ("cucumber", 70), ("tomatoes", 60), ("feta cheese", 25),
            ("romaine lettuce", 30),
        ]),
        "vision-support": ("Kale Carrot Mango Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("edamame", 70),
            ("carrots", 60), ("mango", 50), ("kale", 40),
            ("pumpkin seeds", 8),
        ]),
        "immune-support": ("Bell Pepper Orange Chickpea Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned chickpeas", 80),
            ("bell peppers", 60), ("orange", 50), ("spinach", 30),
            ("almonds", 10),
        ]),
        "joint-mobility": ("Spinach Strawberry Walnut Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned chickpeas", 70),
            ("cucumber", 50), ("strawberry", 60), ("spinach", 40),
            ("walnuts", 12),
        ]),
        "liver-support": ("Avocado Apple Cabbage Salad Jar", [
            ("olive oil", 6), ("lime juice", 10), ("canned chickpeas", 70),
            ("cabbage", 60), ("apple", 50), ("avocado", 40), ("arugula", 25),
        ]),
        "prenatal-support": ("Chickpea Spinach Pepper Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned chickpeas", 80),
            ("bell peppers", 50), ("tomatoes", 50), ("spinach", 50),
            ("pumpkin seeds", 10),
        ]),
        "stress-relief": ("Pomegranate Spinach Almond Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned chickpeas", 70),
            ("cucumber", 60), ("pomegranate", 40), ("spinach", 40),
            ("almonds", 12),
        ]),
        "thyroid-support": ("Tuna Tomato Cashew Salad Jar", [
            ("olive oil", 8), ("lime juice", 10), ("canned tuna", 70),
            ("tomatoes", 60), ("cucumber", 60), ("romaine lettuce", 30),
            ("cashews", 10),
        ]),
        "weight-balance": ("Orange Cabbage Edamame Salad Jar", [
            ("olive oil", 5), ("lime juice", 12), ("edamame", 80),
            ("cabbage", 70), ("orange", 60), ("carrots", 40),
            ("romaine lettuce", 30),
        ]),
    },
    WRAP: {
        "iron-support": ("Hummus Spinach Pepper Wrap", [
            ("whole wheat tortilla", 60), ("hummus", 40),
            ("canned chickpeas", 40), ("bell peppers", 50), ("spinach", 30),
            ("pumpkin seeds", 8),
        ]),
        "inflammation-support": ("Chickpea Carrot Turmeric Wrap", [
            ("whole wheat tortilla", 60), ("greek yogurt", 30),
            ("canned chickpeas", 60), ("carrots", 40), ("spinach", 20),
            ("turmeric", 1),
        ]),
        "circulation-support": ("Beet Hummus Arugula Wrap", [
            ("whole wheat tortilla", 60), ("hummus", 40), ("beets", 50),
            ("cucumber", 30), ("arugula", 20), ("walnuts", 8),
        ]),
        "blood-pressure-support": ("Banana Almond Butter Wrap", [
            ("whole wheat tortilla", 60), ("almond butter", 16),
            ("banana", 80), ("walnuts", 6),
        ]),
        "bone-strength": ("Feta Spinach Chickpea Wrap", [
            ("whole wheat tortilla", 60), ("feta cheese", 20),
            ("canned chickpeas", 40), ("tomatoes", 50), ("cucumber", 40),
            ("spinach", 30),
        ]),
        "cholesterol-support": ("Black Bean Avocado Wrap", [
            ("whole wheat tortilla", 60), ("avocado", 40),
            ("canned black beans", 60), ("tomatoes", 40),
            ("romaine lettuce", 20), ("lime juice", 5),
        ]),
        "oral-health": ("Cottage Cheese Cucumber Wrap", [
            ("whole wheat tortilla", 60), ("cottage cheese", 70),
            ("cucumber", 50), ("carrots", 40), ("spinach", 15),
        ]),
        "blood-sugar-support": ("Chickpea Feta Cucumber Wrap", [
            ("whole wheat tortilla", 60), ("greek yogurt", 20),
            ("canned chickpeas", 50), ("feta cheese", 20), ("cucumber", 50),
            ("tomatoes", 40),
        ]),
        "vision-support": ("Carrot Hummus Spinach Wrap", [
            ("whole wheat tortilla", 60), ("hummus", 40), ("carrots", 50),
            ("bell peppers", 30), ("spinach", 30),
        ]),
        "immune-support": ("Strawberry Kiwi Yogurt Wrap", [
            ("whole wheat tortilla", 60), ("greek yogurt", 50),
            ("strawberry", 50), ("kiwi", 40), ("almonds", 8),
        ]),
        "joint-mobility": ("Chickpea Spinach Walnut Wrap", [
            ("whole wheat tortilla", 60), ("hummus", 30),
            ("canned chickpeas", 40), ("tomatoes", 40), ("spinach", 25),
            ("walnuts", 10),
        ]),
        "liver-support": ("Avocado Apple Arugula Wrap", [
            ("whole wheat tortilla", 60), ("avocado", 40),
            ("canned chickpeas", 40), ("apple", 50), ("arugula", 20),
            ("lime juice", 5),
        ]),
        "prenatal-support": ("Banana Kiwi Yogurt Wrap", [
            ("whole wheat tortilla", 60), ("greek yogurt", 50),
            ("banana", 50), ("kiwi", 40), ("pumpkin seeds", 6),
        ]),
        "stress-relief": ("Hummus Cucumber Cashew Wrap", [
            ("whole wheat tortilla", 60), ("hummus", 40), ("cucumber", 50),
            ("carrots", 30), ("spinach", 20), ("cashews", 10),
        ]),
        "thyroid-support": ("Tuna Cucumber Wrap", [
            ("whole wheat tortilla", 60), ("greek yogurt", 25),
            ("canned tuna", 60), ("cucumber", 50), ("romaine lettuce", 20),
        ]),
        "weight-balance": ("Chickpea Cabbage Carrot Wrap", [
            ("whole wheat tortilla", 60), ("greek yogurt", 30),
            ("canned chickpeas", 40), ("cabbage", 50), ("carrots", 40),
            ("cucumber", 40),
        ]),
    },
}

# Ingredients these recipes add that the oats, bowl and bites recipes do not
# use. The ingredient check script looks each one up in the live database;
# any that are missing get a nutrition migration before launch.
NEW_INGREDIENTS = (
    "whole wheat tortilla", "hummus", "feta cheese", "olive oil",
    "canned tuna", "canned chickpeas", "canned black beans",
    "canned kidney beans",
)
