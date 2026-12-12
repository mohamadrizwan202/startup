"""Reviewed no-cook recipes beyond smoothies: overnight oats, breakfast
bowls and energy bites, for the six public goals on the /app page.

Same engine as the smoothie presets: each preset lists ingredient
proportions in grams, the engine scales them to the timing's target weight
and calculates nutrition from the nutrition_facts table. Every ingredient
here already exists in that table.

Rules for these recipes:
- names describe ingredients only; no health claims anywhere;
- no added sugar or syrups (bites are sweetened by dates and dried fruit);
- ingredients that are a poor fit for a goal are left out.
"""

from __future__ import annotations

from copy import deepcopy
from statistics import median

from goal_preset_recipe import (
    GoalPresetRecipeInputError,
    _build_recipe_from_preset,
    _build_scaled_weights,
    _calculate_personalized_ingredients,
    _normalize_personalization_selections,
    _normalize_required_slug,
)

SMOOTHIE = "smoothie"
OVERNIGHT_OATS = "overnight-oats"
BREAKFAST_BOWL = "breakfast-bowl"
ENERGY_BITES = "energy-bites"

SUPPORTED_FORMATS = (SMOOTHIE, OVERNIGHT_OATS, BREAKFAST_BOWL, ENERGY_BITES)

_MEAL_AND_SNACK_WEIGHTS = {
    "breakfast": 300.0,
    "morning-snack": 150.0,
    "lunch": 300.0,
    "afternoon-snack": 150.0,
    "dinner": 300.0,
    "bedtime": 150.0,
}

# Bites: 4 bites (~90 g) at meals, 2 bites (~45 g) for snacks and bedtime.
_BITES_WEIGHTS = {
    "breakfast": 90.0,
    "morning-snack": 45.0,
    "lunch": 90.0,
    "afternoon-snack": 45.0,
    "dinner": 90.0,
    "bedtime": 45.0,
}

_TIMING_TARGET_WEIGHT_G = {
    OVERNIGHT_OATS: _MEAL_AND_SNACK_WEIGHTS,
    BREAKFAST_BOWL: _MEAL_AND_SNACK_WEIGHTS,
    ENERGY_BITES: _BITES_WEIGHTS,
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
    "dates": "Pitted Dates",
    "dried fig": "Dried Figs",
    "dried blueberries": "Dried Blueberries",
    "dried mango": "Dried Mango",
    "flax seeds": "Ground Flax Seeds",
    "chia seed": "Chia Seeds",
    "hemp seeds": "Hemp Seeds",
    "pumpkin seeds": "Pumpkin Seeds",
    "walnuts": "Walnuts",
    "almonds": "Almonds",
    "cashews": "Cashews",
    "peanut butter": "Peanut Butter",
    "almond butter": "Almond Butter",
    "cinnamon": "Cinnamon",
}


def _preset(display_name, items):
    return {
        "display_name": display_name,
        "proportion_source": "reviewed_food_format_composition",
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


_PRESETS = {
    OVERNIGHT_OATS: {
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
    },
    BREAKFAST_BOWL: {
        ("skin-glow", "a"): _preset("Kiwi Strawberry Yogurt Bowl", [
            ("greek yogurt", 180), ("kiwi", 50), ("strawberry", 40),
            ("pumpkin seeds", 10), ("oats", 15), ("flax seeds", 5),
        ]),
        ("skin-glow", "b"): _preset("Pomegranate Walnut Yogurt Bowl", [
            ("greek yogurt", 170), ("pomegranate", 50), ("blueberry", 40),
            ("walnuts", 12), ("oats", 20), ("chia seed", 8),
        ]),
        ("gut-health", "a"): _preset("Kefir Raspberry Chia Bowl", [
            ("kefir", 150), ("chia seed", 20), ("raspberry", 60),
            ("banana", 40), ("oats", 20), ("pumpkin seeds", 10),
        ]),
        ("gut-health", "b"): _preset("Kiwi Fig Yogurt Bowl", [
            ("greek yogurt", 160), ("kiwi", 50), ("figs", 40),
            ("oats", 25), ("flax seeds", 10), ("almonds", 15),
        ]),
        ("brain-focus", "a"): _preset("Blueberry Walnut Yogurt Bowl", [
            ("greek yogurt", 170), ("blueberry", 70), ("walnuts", 15),
            ("oats", 25), ("chia seed", 10), ("cinnamon", 1),
        ]),
        ("brain-focus", "b"): _preset("Blackberry Chia Pudding Bowl", [
            ("milk", 150), ("chia seed", 25), ("blackberry", 60),
            ("pumpkin seeds", 12), ("oats", 20), ("cinnamon", 1),
        ]),
        ("heart-support", "a"): _preset("Apple Cinnamon Oat Yogurt Bowl", [
            ("greek yogurt", 160), ("apple", 60), ("oats", 30),
            ("walnuts", 12), ("flax seeds", 10), ("cinnamon", 2),
        ]),
        ("heart-support", "b"): _preset("Berry Flax Almond Bowl", [
            ("greek yogurt", 160), ("strawberry", 50), ("blueberry", 40),
            ("oats", 25), ("almonds", 12), ("flax seeds", 10),
        ]),
        ("energy-stamina", "a"): _preset("Banana Peanut Butter Yogurt Bowl", [
            ("greek yogurt", 160), ("banana", 70), ("oats", 30),
            ("peanut butter", 15), ("chia seed", 8),
        ]),
        ("energy-stamina", "b"): _preset("Mango Coconut Chia Pudding Bowl", [
            ("coconut milk", 150), ("chia seed", 25), ("mango", 70),
            ("oats", 25), ("pumpkin seeds", 10),
        ]),
        ("muscle-health", "a"): _preset("Strawberry Hemp Almond Yogurt Bowl", [
            ("greek yogurt", 200), ("strawberry", 60), ("hemp seeds", 15),
            ("oats", 20), ("almonds", 8),
        ]),
        ("muscle-health", "b"): _preset("Tart Cherry Almond Yogurt Bowl", [
            ("greek yogurt", 190), ("tart cherries", 60), ("almonds", 15),
            ("oats", 20), ("hemp seeds", 10),
        ]),
    },
    ENERGY_BITES: {
        ("skin-glow", "a"): _preset("Pumpkin Seed Almond Bites", [
            ("oats", 30), ("almond butter", 20), ("dates", 25),
            ("pumpkin seeds", 10), ("flax seeds", 5),
        ]),
        ("skin-glow", "b"): _preset("Walnut Date Bites", [
            ("oats", 30), ("dates", 30), ("walnuts", 20),
            ("chia seed", 5), ("cinnamon", 1),
        ]),
        ("gut-health", "a"): _preset("Fig Chia Bites", [
            ("oats", 30), ("dried fig", 25), ("almond butter", 20),
            ("chia seed", 8), ("flax seeds", 5),
        ]),
        ("gut-health", "b"): _preset("Date Flax Bites", [
            ("oats", 30), ("dates", 28), ("peanut butter", 18),
            ("flax seeds", 8), ("cinnamon", 1),
        ]),
        ("brain-focus", "a"): _preset("Blueberry Walnut Bites", [
            ("oats", 30), ("walnuts", 20), ("dates", 20),
            ("dried blueberries", 10), ("chia seed", 5),
        ]),
        ("brain-focus", "b"): _preset("Pumpkin Seed Walnut Bites", [
            ("oats", 30), ("walnuts", 15), ("pumpkin seeds", 12),
            ("dates", 25), ("flax seeds", 5),
        ]),
        ("heart-support", "a"): _preset("Almond Flax Oat Bites", [
            ("oats", 35), ("almond butter", 20), ("dates", 22),
            ("flax seeds", 8), ("cinnamon", 1),
        ]),
        ("heart-support", "b"): _preset("Walnut Cinnamon Bites", [
            ("oats", 35), ("walnuts", 18), ("dates", 25),
            ("chia seed", 5), ("cinnamon", 2),
        ]),
        ("energy-stamina", "a"): _preset("Peanut Butter Oat Bites", [
            ("oats", 35), ("peanut butter", 22), ("dates", 25),
            ("chia seed", 5),
        ]),
        ("energy-stamina", "b"): _preset("Mango Cashew Bites", [
            ("oats", 30), ("cashews", 18), ("dried mango", 20),
            ("dates", 15), ("hemp seeds", 5),
        ]),
        ("muscle-health", "a"): _preset("Hemp Almond Bites", [
            ("oats", 30), ("almond butter", 22), ("hemp seeds", 12),
            ("dates", 22),
        ]),
        ("muscle-health", "b"): _preset("Peanut Hemp Bites", [
            ("oats", 30), ("peanut butter", 22), ("hemp seeds", 10),
            ("dates", 20), ("pumpkin seeds", 5),
        ]),
    },
}

_VARIANT_ORDER = ("a", "b")

_METHODS = {
    OVERNIGHT_OATS: (
        "Stir everything together, cover, and refrigerate overnight "
        "(at least 6 hours)."
    ),
    ENERGY_BITES: (
        "Mix everything, roll into balls of about 22 g, and refrigerate "
        "30 minutes."
    ),
}

# Bowls differ by base, so each gets the steps for its own base.
_BOWL_METHODS = {
    "greek yogurt": "Top the Greek yogurt with the rest of the ingredients.",
    "kefir": (
        "Stir the chia seeds into the kefir and let it sit 10 minutes, "
        "then top with the rest of the ingredients."
    ),
    "milk": (
        "Stir the chia seeds into the milk and refrigerate at least "
        "2 hours, then top with the rest of the ingredients."
    ),
    "coconut milk": (
        "Stir the chia seeds into the coconut milk drink and refrigerate "
        "at least 2 hours, then top with the rest of the ingredients."
    ),
}


def _method_for(food_format, preset):
    if food_format == BREAKFAST_BOWL:
        base = preset["ingredients"][0]["nutrition_lookup_name"]
        return _BOWL_METHODS[base]
    return _METHODS[food_format]


def get_format_goal_slugs(food_format) -> tuple[str, ...]:
    """Goals that have reviewed presets for one non-smoothie format."""
    presets = _PRESETS.get(food_format, {})
    return tuple(sorted({goal for goal, _ in presets}))


def build_food_format_recipe(*, food_format, goal, timing, variant="a") -> dict:
    """Build one reviewed oats, bowl or bites preset at its timing weight."""
    presets = _PRESETS.get(food_format)
    if presets is None:
        raise GoalPresetRecipeInputError(
            f"unsupported format: {food_format!r}"
        )

    normalized_goal = _normalize_required_slug(goal, field="goal")
    normalized_timing = _normalize_required_slug(timing, field="timing")
    normalized_variant = _normalize_required_slug(variant, field="variant")

    target_weight_g = _TIMING_TARGET_WEIGHT_G[food_format].get(
        normalized_timing
    )
    if target_weight_g is None:
        raise GoalPresetRecipeInputError(
            f"unsupported preset timing: {normalized_timing!r}"
        )

    # Smoothies have up to three variants; these formats have two. Wrap
    # around so "Build another" keeps cycling.
    if normalized_variant not in _VARIANT_ORDER:
        normalized_variant = "a"

    preset = presets.get((normalized_goal, normalized_variant))
    if preset is None:
        raise GoalPresetRecipeInputError(
            "this recipe type is not available for this goal yet"
        )

    recipe = _build_recipe_from_preset(
        normalized_goal=normalized_goal,
        normalized_timing=normalized_timing,
        normalized_variant=normalized_variant,
        target_weight_g=target_weight_g,
        preset=preset,
    )
    recipe["format"] = food_format
    recipe["method"] = _method_for(food_format, preset)
    recipe["preset_contract"]["format"] = food_format
    return recipe


# ── Personalization for oats, bowls and bites ──────────────────────────────
#
# Same rules as the smoothie editor: the user edits ingredients and exact
# amounts, nutrition is recalculated from those amounts, and the result is
# never rescaled. Each format only offers ingredients that format's reviewed
# recipes use, so oats get oat-friendly choices rather than smoothie ones.

_FORMAT_NOUNS = {
    OVERNIGHT_OATS: "Overnight Oats",
    BREAKFAST_BOWL: "Bowl",
    ENERGY_BITES: "Bites",
}

# Snapshots store "<format>/<variant>" in their existing variant column so
# no database change is needed; smoothie snapshots keep the plain variant.
_SNAPSHOT_VARIANT_SEPARATOR = "/"


def encode_snapshot_variant(food_format, variant) -> str:
    """Store the format with the variant for non-smoothie personalizations."""
    if not food_format or food_format == SMOOTHIE:
        return variant
    return f"{food_format}{_SNAPSHOT_VARIANT_SEPARATOR}{variant}"


def decode_snapshot_variant(stored) -> tuple[str, str]:
    """Return (format, variant) from a stored snapshot variant."""
    if isinstance(stored, str) and _SNAPSHOT_VARIANT_SEPARATOR in stored:
        food_format, variant = stored.split(_SNAPSHOT_VARIANT_SEPARATOR, 1)
        if food_format in _PRESETS:
            return food_format, variant
    return SMOOTHIE, stored


def _require_food_format(food_format) -> dict:
    presets = _PRESETS.get(food_format)
    if presets is None:
        raise GoalPresetRecipeInputError(
            f"unsupported format: {food_format!r}"
        )
    return presets


def _format_variant(variant) -> str:
    normalized = _normalize_required_slug(variant, field="variant")
    return normalized if normalized in _VARIANT_ORDER else "a"


def _format_catalog_definitions(food_format) -> dict[str, dict]:
    """Every ingredient any reviewed recipe of this format uses."""
    definitions: dict[str, dict] = {}
    for preset in _require_food_format(food_format).values():
        for ingredient in preset["ingredients"]:
            definitions.setdefault(
                ingredient["id"],
                {
                    "id": ingredient["id"],
                    "display_name": ingredient["display_name"],
                    "nutrition_lookup_name": (
                        ingredient["nutrition_lookup_name"]
                    ),
                },
            )
    return definitions


def _format_goal_aligned_ids(food_format, goal) -> list[str]:
    ids: list[str] = []
    for (preset_goal, _), preset in sorted(
        _require_food_format(food_format).items()
    ):
        if preset_goal != goal:
            continue
        for ingredient in preset["ingredients"]:
            if ingredient["id"] not in ids:
                ids.append(ingredient["id"])
    return ids


def _format_target_weight(food_format, timing) -> float:
    target_weight_g = _TIMING_TARGET_WEIGHT_G[food_format].get(timing)
    if target_weight_g is None:
        raise GoalPresetRecipeInputError(
            f"unsupported preset timing: {timing!r}"
        )
    return target_weight_g


def _friendly_amount(value: float) -> float:
    if value >= 25:
        return float(max(5, round(value / 5) * 5))
    if value >= 5:
        return float(round(value))
    if value >= 1:
        return round(value, 1)
    return round(value, 3)


def get_format_personalization_ingredient_options(
    *,
    food_format,
    goal,
    timing,
    variant="a",
) -> dict:
    """Editor catalog for one format, with starting amounts in grams.

    Starting amounts come from this format's reviewed recipes at the
    timing's portion: the current recipe first, then the same goal's other
    recipe, then other goals. They are editable starting points only.
    """
    presets = _require_food_format(food_format)
    normalized_goal = _normalize_required_slug(goal, field="goal")
    normalized_timing = _normalize_required_slug(timing, field="timing")
    normalized_variant = _format_variant(variant)
    target_weight_g = _format_target_weight(food_format, normalized_timing)

    def preset_amounts(preset) -> dict[str, float]:
        weights = _build_scaled_weights(
            preset["ingredients"], target_weight_g=target_weight_g,
        )
        return {
            ingredient["id"]: float(weight)
            for ingredient, weight in zip(
                preset["ingredients"], weights, strict=True,
            )
        }

    amounts: dict[str, dict] = {}

    def apply(selected_presets, source):
        observed: dict[str, list[float]] = {}
        for preset in selected_presets:
            for ingredient_id, value in preset_amounts(preset).items():
                if ingredient_id not in amounts:
                    observed.setdefault(ingredient_id, []).append(value)
        for ingredient_id, values in observed.items():
            amounts[ingredient_id] = {
                "amount": _friendly_amount(float(median(values))),
                "amount_source": source,
            }

    current = presets.get((normalized_goal, normalized_variant))
    if current is None:
        raise GoalPresetRecipeInputError(
            "this recipe type is not available for this goal yet"
        )
    apply([current], "current_reviewed_recipe_component")
    apply(
        [
            preset for (preset_goal, preset_variant), preset
            in sorted(presets.items())
            if preset_goal == normalized_goal
            and preset_variant != normalized_variant
        ],
        "same_goal_reviewed_recipe_component",
    )
    apply(
        [
            preset for (preset_goal, _), preset in sorted(presets.items())
            if preset_goal != normalized_goal
        ],
        "other_goal_reviewed_recipe_component",
    )

    ingredients = []
    for ingredient_id, definition in sorted(
        _format_catalog_definitions(food_format).items(),
        key=lambda item: item[1]["display_name"],
    ):
        option = {
            "id": ingredient_id,
            "display_name": definition["display_name"],
            "unit": "g",
        }
        option.update(
            amounts.get(ingredient_id)
            or {"amount": None, "amount_source": "manual_amount_required"}
        )
        ingredients.append(option)

    return {
        "format": food_format,
        "goal": normalized_goal,
        "goal_aligned_ingredient_ids": _format_goal_aligned_ids(
            food_format, normalized_goal,
        ),
        "timing": normalized_timing,
        "variant": normalized_variant,
        "ingredients": ingredients,
    }


def build_personalized_food_format_recipe(
    *,
    food_format,
    goal,
    timing,
    variant,
    ingredient_selections,
) -> dict:
    """Build one personalized oats, bowl or bites recipe from exact amounts."""
    presets = _require_food_format(food_format)
    normalized_goal = _normalize_required_slug(goal, field="goal")
    normalized_timing = _normalize_required_slug(timing, field="timing")
    normalized_variant = _format_variant(variant)

    normalized_selections = _normalize_personalization_selections(
        ingredient_selections
    )
    target_weight_g = _format_target_weight(food_format, normalized_timing)

    preset = presets.get((normalized_goal, normalized_variant))
    if preset is None:
        raise GoalPresetRecipeInputError(
            "this recipe type is not available for this goal yet"
        )

    catalog = _format_catalog_definitions(food_format)
    selected_ids = [selection["id"] for selection in normalized_selections]
    unsupported = [
        ingredient_id for ingredient_id in selected_ids
        if ingredient_id not in catalog
    ]
    if unsupported:
        raise GoalPresetRecipeInputError(
            "ingredient is not supported for personalization: "
            f"'{unsupported[0]}'"
        )
    if len(selected_ids) < 3:
        raise GoalPresetRecipeInputError(
            "at least 3 ingredients are required"
        )

    goal_aligned_ids = set(
        _format_goal_aligned_ids(food_format, normalized_goal)
    )
    outside_goal_ids = [
        ingredient_id for ingredient_id in selected_ids
        if ingredient_id not in goal_aligned_ids
    ]
    noun = _FORMAT_NOUNS[food_format]
    display_name = (
        f"Custom {noun}"
        if outside_goal_ids
        else f"{normalized_goal.replace('-', ' ').title()} {noun}"
    )

    definitions = [deepcopy(catalog[ingredient_id]) for ingredient_id in selected_ids]
    amounts_by_id = {
        selection["id"]: selection["amount"]
        for selection in normalized_selections
    }
    result_ingredients, result_batch = _calculate_personalized_ingredients(
        definitions,
        amounts_by_id,
    )

    return {
        "goal": normalized_goal,
        "timing": normalized_timing,
        "variant": normalized_variant,
        "format": food_format,
        "method": _method_for(food_format, preset),
        "display_name": display_name,
        "target_weight_g": target_weight_g,
        "ingredients": result_ingredients,
        "batch": result_batch,
        "portion": None,
        "preset_contract": {
            "personalized": True,
            "format": food_format,
            "uses_age": False,
            "uses_sex": False,
            "uses_eer": False,
            "weight_source": "explicit_user_amounts",
            "composition_source": "explicit_user_ingredient_amounts",
            "timing_target_applied": False,
            "goal_alignment": (
                "custom" if outside_goal_ids else "goal_aligned"
            ),
            "outside_goal_ingredient_ids": outside_goal_ids,
        },
    }
