"""Reviewed overnight oats presets for the public goal flow.

Same engine as the smoothie presets: each preset lists ingredient
proportions (grams for a ~300 g breakfast serving), the engine scales them
to the timing's target weight and calculates nutrition from the
nutrition_facts table. Every ingredient here already exists in that table.

Rules for these recipes:
- names describe ingredients only; no health claims anywhere;
- no added sugar or syrups;
- ingredients that are a poor fit for a goal are left out.
"""

from __future__ import annotations

from goal_preset_recipe import (
    GoalPresetRecipeInputError,
    _build_recipe_from_preset,
    _normalize_required_slug,
)

FORMAT_SLUG = "overnight-oats"

# Breakfast, lunch and dinner get a full serving; snacks and bedtime half.
_OATS_TIMING_TARGET_WEIGHT_G = {
    "breakfast": 300.0,
    "morning-snack": 150.0,
    "lunch": 300.0,
    "afternoon-snack": 150.0,
    "dinner": 300.0,
    "bedtime": 150.0,
}

_DISPLAY_NAMES = {
    "oats": "Rolled Oats",
    "oat milk": "Oat Milk",
    "almond milk": "Almond Milk",
    "soy milk": "Soy Milk",
    "coconut milk": "Coconut Milk Drink",
    "milk": "Milk",
    "kefir": "Plain Kefir",
    "greek yogurt": "Plain Greek Yogurt",
    "blueberry": "Blueberries",
    "blackberry": "Blackberries",
    "raspberry": "Raspberries",
    "strawberry": "Strawberries",
    "pomegranate": "Pomegranate Seeds",
    "tart cherries": "Tart Cherries",
    "apple": "Apple, Grated",
    "banana": "Banana",
    "kiwi": "Kiwi",
    "figs": "Fresh Figs",
    "mango": "Mango",
    "flax seeds": "Ground Flax Seeds",
    "chia seed": "Chia Seeds",
    "hemp seeds": "Hemp Seeds",
    "pumpkin seeds": "Pumpkin Seeds",
    "walnuts": "Walnuts",
    "almonds": "Almonds",
    "peanut butter": "Peanut Butter",
    "cinnamon": "Cinnamon",
}


def _preset(display_name, items):
    return {
        "display_name": display_name,
        "proportion_source": "reviewed_overnight_oats_composition",
        "ingredients": tuple(
            {
                "id": lookup.replace(" ", "-"),
                "display_name": _DISPLAY_NAMES[lookup],
                "nutrition_lookup_name": lookup,
                "proportion": float(grams),
            }
            for lookup, grams in items
        ),
    }


_OATS_PRESETS = {
    ("skin-glow", "a"): _preset("Pomegranate Walnut Overnight Oats", [
        ("oats", 45), ("almond milk", 120), ("greek yogurt", 50),
        ("pomegranate", 50), ("strawberry", 20), ("walnuts", 10),
        ("flax seeds", 5),
    ]),
    ("skin-glow", "b"): _preset("Kiwi Strawberry Pumpkin Seed Overnight Oats", [
        ("oats", 45), ("oat milk", 120), ("greek yogurt", 50),
        ("kiwi", 40), ("strawberry", 35), ("pumpkin seeds", 10),
    ]),
    ("gut-health", "a"): _preset("Kefir Raspberry Chia Overnight Oats", [
        ("oats", 45), ("kefir", 130), ("chia seed", 12),
        ("raspberry", 70), ("banana", 40),
    ]),
    ("gut-health", "b"): _preset("Kiwi Fig Overnight Oats", [
        ("oats", 45), ("kefir", 120), ("greek yogurt", 40),
        ("kiwi", 60), ("figs", 30), ("flax seeds", 8),
    ]),
    ("brain-focus", "a"): _preset("Blueberry Walnut Overnight Oats", [
        ("oats", 45), ("milk", 130), ("greek yogurt", 50),
        ("blueberry", 60), ("walnuts", 10), ("chia seed", 5),
    ]),
    ("brain-focus", "b"): _preset("Blackberry Pumpkin Seed Overnight Oats", [
        ("oats", 45), ("oat milk", 130), ("greek yogurt", 50),
        ("blackberry", 60), ("pumpkin seeds", 10), ("flax seeds", 5),
    ]),
    ("heart-support", "a"): _preset("Blueberry Flax Overnight Oats", [
        ("oats", 50), ("oat milk", 120), ("greek yogurt", 50),
        ("blueberry", 60), ("flax seeds", 10), ("walnuts", 8),
        ("cinnamon", 1),
    ]),
    ("heart-support", "b"): _preset("Apple Cinnamon Walnut Overnight Oats", [
        ("oats", 50), ("soy milk", 125), ("greek yogurt", 35),
        ("apple", 70), ("walnuts", 10), ("chia seed", 8),
        ("cinnamon", 2),
    ]),
    ("energy-stamina", "a"): _preset("Banana Peanut Butter Overnight Oats", [
        ("oats", 50), ("milk", 150), ("banana", 70),
        ("peanut butter", 15), ("chia seed", 8), ("cinnamon", 1),
    ]),
    ("energy-stamina", "b"): _preset("Mango Coconut Overnight Oats", [
        ("oats", 50), ("coconut milk", 130), ("mango", 70),
        ("greek yogurt", 40), ("pumpkin seeds", 8),
    ]),
    ("muscle-health", "a"): _preset("Strawberry Hemp Overnight Oats", [
        ("oats", 45), ("greek yogurt", 100), ("milk", 95),
        ("strawberry", 50), ("hemp seeds", 10),
    ]),
    ("muscle-health", "b"): _preset("Tart Cherry Almond Overnight Oats", [
        ("oats", 45), ("soy milk", 110), ("greek yogurt", 80),
        ("tart cherries", 50), ("almonds", 10), ("hemp seeds", 5),
    ]),
}

_VARIANT_ORDER = ("a", "b")


def get_overnight_oats_goal_slugs() -> tuple[str, ...]:
    """Goals that have reviewed overnight oats presets."""
    return tuple(sorted({goal for goal, _ in _OATS_PRESETS}))


def build_overnight_oats_recipe(*, goal, timing, variant="a") -> dict:
    """Build one reviewed overnight oats preset at its timing weight."""
    normalized_goal = _normalize_required_slug(goal, field="goal")
    normalized_timing = _normalize_required_slug(timing, field="timing")
    normalized_variant = _normalize_required_slug(variant, field="variant")

    target_weight_g = _OATS_TIMING_TARGET_WEIGHT_G.get(normalized_timing)
    if target_weight_g is None:
        raise GoalPresetRecipeInputError(
            f"unsupported preset timing: {normalized_timing!r}"
        )

    # Smoothies have up to three variants; oats have two. Wrap around so
    # "Build another" keeps working when a smoothie variant is requested.
    if normalized_variant not in _VARIANT_ORDER:
        normalized_variant = "a"

    preset = _OATS_PRESETS.get((normalized_goal, normalized_variant))
    if preset is None:
        raise GoalPresetRecipeInputError(
            "overnight oats are not available for this goal yet"
        )

    recipe = _build_recipe_from_preset(
        normalized_goal=normalized_goal,
        normalized_timing=normalized_timing,
        normalized_variant=normalized_variant,
        target_weight_g=target_weight_g,
        preset=preset,
    )
    recipe["format"] = FORMAT_SLUG
    recipe["preset_contract"]["format"] = FORMAT_SLUG
    return recipe
