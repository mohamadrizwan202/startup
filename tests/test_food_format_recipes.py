"""Oats, bowl and bites presets: real nutrition values, goals, timings, API."""

import sys
from types import ModuleType
from unittest.mock import MagicMock

import pytest

_requests_stub = ModuleType("requests")
_requests_stub.__getattr__ = lambda _name: MagicMock()
sys.modules.setdefault("requests", _requests_stub)

import recipe_calculator  # noqa: E402
import startup_recovered as app_module  # noqa: E402
from goal_preset_recipe import GoalPresetRecipeInputError  # noqa: E402
from food_format_recipes import (  # noqa: E402
    build_food_format_recipe,
    get_format_goal_slugs,
)

FORMATS = ("overnight-oats", "breakfast-bowl", "energy-bites")


def build_overnight_oats_recipe(**kwargs):
    return build_food_format_recipe(food_format="overnight-oats", **kwargs)

# Per-100 g values copied from the nutrition_facts table:
# calories, protein, carbs, fat, fiber, sugar, sodium (mg).
NUTRITION = {
    "oats": (389, 17, 66, 7, 11, 1, 2),
    "oat milk": (43, 1, 6.7, 1.5, 0.8, 2.2, 42),
    "almond milk": (15, 0.6, 1.3, 1.2, 0.2, 0.2, 72),
    "soy milk": (39, 3.4, 2, 2, 0.4, 1.2, 45),
    "coconut milk": (20, 0.2, 2.1, 1.5, 0, 1.8, 15),
    "milk": (42, 3.4, 5, 1, 0, 5, 44),
    "kefir": (43, 3.79, 4.77, 1.02, 0, 4.61, 40),
    "greek yogurt": (59, 10, 3.6, 0.4, 0, 3.6, 36),
    "blueberry": (57, 0.7, 14, 0.3, 2.4, 10, 1),
    "blackberry": (43, 1.4, 10, 0.5, 5.3, 4.9, 1),
    "raspberry": (52, 1.2, 12, 0.7, 6.5, 4.4, 1),
    "strawberry": (32, 0.7, 8, 0.3, 2, 4.9, 1),
    "pomegranate": (83, 1.7, 18.7, 1.2, 4, 13.7, 3),
    "tart cherries": (50, 1, 12, 0.3, 1.6, 8.5, 0),
    "apple": (52, 0.3, 14, 0.2, 2.4, 10, 1),
    "banana": (89, 1.1, 23, 0.3, 2.6, 12, 1),
    "kiwi": (61, 1.1, 14.7, 0.5, 3, 9, 3),
    "figs": (74, 0.8, 19, 0.3, 3, 16, 1),
    "mango": (60, 0.8, 15, 0.38, 1.6, 13.7, 1),
    "flax seeds": (534, 18.29, 28.88, 42.16, 27.3, 1.55, 30),
    "chia seed": (486, 17, 42, 31, 34, 0, 16),
    "hemp seeds": (553, 31.56, 8.67, 48.75, 4, 1.5, 5),
    "pumpkin seeds": (559, 30.23, 10.71, 49.05, 6, 1.4, 7),
    "walnuts": (654, 15, 14, 65, 6.7, 2.6, 2),
    "almonds": (579, 21, 22, 50, 12, 4.4, 1),
    "peanut butter": (588, 25, 20, 50, 6, 9.2, 17),
    "almond butter": (614, 21, 19, 56, 10, 4.4, 7),
    "dates": (282, 2.5, 75, 0.4, 8, 63, 1),
    "dried fig": (249, 3.3, 63.9, 0.9, 9.8, 47.9, 10),
    "dried blueberries": (317, 2.5, 80, 2.5, 7.5, 65, 3),
    "dried mango": (319, 2.5, 78, 0.4, 2.4, 66.3, 35),
    "cashews": (553, 18, 30, 44, 3.3, 5.9, 12),
    "cinnamon": (247, 4, 81, 1.2, 53, 2.2, 10),
    # Used by the account health-goal recipes (USDA per-100 g values).
    "orange": (47, 0.9, 11.8, 0.1, 2.4, 9.4, 0),
    "pineapple": (50, 0.5, 13.1, 0.1, 1.4, 9.9, 1),
    "papaya": (43, 0.5, 10.8, 0.3, 1.7, 7.8, 8),
    "ginger": (80, 1.8, 17.8, 0.8, 2, 1.7, 13),
    "turmeric": (312, 9.7, 67.1, 3.3, 22.7, 3.2, 27),
    "flax milk": (10, 0, 0.4, 1, 0, 0, 33),
    # Chia pudding, smoothie bowl, salad jar and wrap ingredients
    # (USDA per-100 g reference values; canned items drained).
    "skyr": (60, 10.67, 4, 0, 0, 2.67, 36.67),
    "lime juice": (25, 0.42, 8.42, 0.07, 0.4, 1.69, 2),
    "olive oil": (884, 0, 0, 100, 0, 0, 2),
    "canned chickpeas": (138, 7, 22.9, 2.5, 6.3, 4, 212),
    "canned black beans": (118, 6.9, 19.8, 1.3, 6.9, 0.23, 218),
    "canned kidney beans": (124, 8, 21.5, 1.05, 5.5, 3.8, 231),
    "canned tuna": (90, 19, 0, 0.94, 0, 0, 220),
    "edamame": (121, 11.9, 8.9, 5.2, 5.2, 2.2, 6),
    "tofu": (144, 17.3, 2.8, 8.7, 2.3, 0.6, 14),
    "feta cheese": (264, 14.21, 4.09, 21.28, 0, 4.09, 917),
    "cottage cheese": (98, 11.1, 3.4, 4.3, 0, 2.7, 364),
    "hummus": (237, 7.8, 15, 17.8, 5.5, 0.6, 426),
    "whole wheat tortilla": (310, 9.8, 45.9, 9.8, 9.8, 2.4, 617),
    "cucumber": (15, 0.65, 3.6, 0.1, 0.5, 1.7, 2),
    "tomatoes": (18, 0.9, 3.9, 0.2, 1.2, 2.6, 5),
    "bell peppers": (31, 1, 6, 0.3, 2.1, 4.2, 4),
    "carrots": (41, 0.9, 9.6, 0.2, 2.8, 4.7, 69),
    "cabbage": (25, 1.3, 5.8, 0.1, 2.5, 3.2, 18),
    "celery": (16, 0.7, 3, 0.2, 1.6, 1.3, 80),
    "spinach": (23, 2.9, 3.6, 0.4, 2.2, 0.4, 79),
    "kale": (35, 2.9, 4.4, 1.5, 4.1, 1, 53),
    "romaine lettuce": (17, 1.2, 3.3, 0.3, 2.1, 1.2, 8),
    "arugula": (25, 2.6, 3.7, 0.7, 1.6, 2, 27),
    "beets": (43, 1.6, 9.6, 0.2, 2.8, 6.8, 78),
    "avocado": (160, 2, 8.5, 14.7, 6.7, 0.7, 7),
}


def _lookup(name):
    row = NUTRITION.get(name.strip().lower())
    if row is None:
        return None
    keys = ("calories", "protein", "carbs", "fat", "fiber", "sugar", "sodium")
    return {
        "ingredient": name.strip().lower(),
        "nutrition_per_100g": dict(zip(keys, map(float, row))),
    }


@pytest.fixture(autouse=True)
def _stub_nutrition(monkeypatch):
    monkeypatch.setattr(
        recipe_calculator.nutrition_facts_repository,
        "get_nutrition_facts_exact",
        _lookup,
    )


PUBLIC_GOALS = (
    "brain-focus", "energy-stamina", "gut-health",
    "heart-support", "muscle-health", "skin-glow",
)


def test_every_format_has_two_recipes_for_all_six_goals():
    endings = {"overnight-oats": "Overnight Oats",
               "breakfast-bowl": "Bowl", "energy-bites": "Bites"}
    names = set()
    for food_format in FORMATS:
        assert get_format_goal_slugs(food_format) == PUBLIC_GOALS
        for goal in PUBLIC_GOALS:
            for variant in ("a", "b"):
                recipe = build_food_format_recipe(
                    food_format=food_format, goal=goal,
                    timing="breakfast", variant=variant,
                )
                assert recipe["format"] == food_format
                assert recipe["preset_contract"]["format"] == food_format
                assert recipe["display_name"].endswith(endings[food_format])
                names.add(recipe["display_name"])
    assert len(names) == 36


def test_bites_are_four_at_meals_and_two_for_snacks():
    meal = build_food_format_recipe(
        food_format="energy-bites", goal="energy-stamina", timing="lunch"
    )
    snack = build_food_format_recipe(
        food_format="energy-bites", goal="energy-stamina",
        timing="afternoon-snack",
    )
    assert meal["batch"]["weight_g"] == pytest.approx(90.0)
    assert snack["batch"]["weight_g"] == pytest.approx(45.0)


def test_unknown_format_is_rejected():
    with pytest.raises(GoalPresetRecipeInputError):
        build_food_format_recipe(
            food_format="pizza", goal="skin-glow", timing="breakfast"
        )


def test_breakfast_numbers_match_the_reviewed_doc():
    recipe = build_overnight_oats_recipe(
        goal="heart-support", timing="breakfast", variant="a"
    )
    nutrition = recipe["batch"]["nutrition"]
    # Reviewed recipe is 299 g; the engine scales it to exactly 300 g.
    assert recipe["batch"]["weight_g"] == pytest.approx(300.0)
    assert nutrition["calories"] == pytest.approx(418 * 300 / 299, abs=1.5)
    assert nutrition["protein"] == pytest.approx(18, abs=1)
    assert nutrition["fiber"] == pytest.approx(12, abs=1)


def test_snacks_and_bedtime_are_half_portions():
    for timing in ("morning-snack", "afternoon-snack", "bedtime"):
        recipe = build_overnight_oats_recipe(
            goal="skin-glow", timing=timing, variant="a"
        )
        assert recipe["batch"]["weight_g"] == pytest.approx(150.0)
    for timing in ("breakfast", "lunch", "dinner"):
        recipe = build_overnight_oats_recipe(
            goal="skin-glow", timing=timing, variant="a"
        )
        assert recipe["batch"]["weight_g"] == pytest.approx(300.0)


def test_third_smoothie_variant_wraps_to_first_oats_recipe():
    recipe = build_overnight_oats_recipe(
        goal="gut-health", timing="breakfast", variant="c"
    )
    assert recipe["variant"] == "a"


def test_unknown_goal_or_timing_is_rejected():
    with pytest.raises(GoalPresetRecipeInputError):
        build_overnight_oats_recipe(goal="not-a-goal", timing="breakfast")
    with pytest.raises(GoalPresetRecipeInputError):
        build_overnight_oats_recipe(goal="skin-glow", timing="brunch")


def test_no_health_claim_words_in_names():
    banned = ("heart", "gut", "glow", "energy", "protein", "light",
              "detox", "boost", "cure")
    for food_format in FORMATS:
        for goal in PUBLIC_GOALS:
            for variant in ("a", "b"):
                name = build_food_format_recipe(
                    food_format=food_format, goal=goal,
                    timing="breakfast", variant=variant,
                )["display_name"].lower()
                assert not any(word in name for word in banned), name


def _client():
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client()


def test_api_builds_overnight_oats_when_asked():
    response = _client().post(
        "/api/build-goal-preset",
        json={"goal": "energy-stamina", "timing": "breakfast",
              "variant": "a", "format": "overnight-oats"},
    )
    assert response.status_code == 200
    recipe = response.get_json()["recipe"]
    assert recipe["format"] == "overnight-oats"
    assert recipe["display_name"] == "Banana Peanut Butter Overnight Oats"


def test_api_rejects_unknown_format():
    response = _client().post(
        "/api/build-goal-preset",
        json={"goal": "skin-glow", "timing": "breakfast",
              "format": "pizza"},
    )
    assert response.status_code == 400


def test_api_oats_for_goal_without_recipes_is_a_clear_400():
    response = _client().post(
        "/api/build-goal-preset",
        json={"goal": "iron-support", "timing": "breakfast",
              "format": "overnight-oats"},
    )
    assert response.status_code == 400
    assert "not available" in response.get_json()["message"]


def test_api_builds_bowls_and_bites():
    for food_format, name in (
        ("breakfast-bowl", "Banana Peanut Butter Yogurt Bowl"),
        ("energy-bites", "Peanut Butter Oat Bites"),
    ):
        response = _client().post(
            "/api/build-goal-preset",
            json={"goal": "energy-stamina", "timing": "breakfast",
                  "format": food_format},
        )
        assert response.status_code == 200
        assert response.get_json()["recipe"]["display_name"] == name


def test_app_page_shows_all_four_formats_with_smoothie_selected():
    html = open("templates/index.html", encoding="utf-8").read()
    for food_format in ("smoothie",) + FORMATS:
        assert f'data-format="{food_format}"' in html
    assert ('class="pf-format-choice is-selected" data-format="smoothie"'
            in html)
    assert 'id="pf-result-formats"' not in html
    assert "format: currentFormat" in html
    assert "Coming soon" not in html


def test_each_bowl_gets_the_steps_for_its_own_base():
    kefir = build_food_format_recipe(
        food_format="breakfast-bowl", goal="gut-health", timing="lunch",
        variant="a",
    )
    yogurt = build_food_format_recipe(
        food_format="breakfast-bowl", goal="gut-health", timing="lunch",
        variant="b",
    )
    pudding = build_food_format_recipe(
        food_format="breakfast-bowl", goal="brain-focus", timing="lunch",
        variant="b",
    )
    assert "kefir" in kefir["method"] and "milk" not in kefir["method"]
    assert yogurt["method"] == (
        "Top the Greek yogurt with the rest of the ingredients."
    )
    assert "refrigerate at least 2 hours" in pudding["method"]
    for food_format in FORMATS:
        for goal in PUBLIC_GOALS:
            for variant in ("a", "b"):
                assert build_food_format_recipe(
                    food_format=food_format, goal=goal,
                    timing="breakfast", variant=variant,
                )["method"]


# ── Recipes for health goals saved to an account ──────────────────────────

def _account_goal_slugs():
    from account_goal_recipe_profiles import ACCOUNT_GOAL_RECIPE_PROFILES
    return sorted({
        profile["goal_slug"]
        for profile in ACCOUNT_GOAL_RECIPE_PROFILES.values()
    })


def test_every_saved_account_goal_has_oats_bowl_and_bites():
    from food_format_recipes import build_account_goal_food_format_recipe
    from account_goal_recipe_profiles import ACCOUNT_GOAL_RECIPE_PROFILES

    assert len(ACCOUNT_GOAL_RECIPE_PROFILES) == 22
    for category_value, profile in ACCOUNT_GOAL_RECIPE_PROFILES.items():
        for food_format in FORMATS:
            recipe = build_account_goal_food_format_recipe(
                food_format=food_format,
                category_value=category_value,
                timing="breakfast",
            )
            assert recipe["format"] == food_format
            assert recipe["goal"] == profile["goal_slug"]
            assert recipe["variant"] == "a"
            contract = recipe["preset_contract"]
            assert contract["account_goal_profile"] is True
            assert contract["account_goal_label"] == profile["label"]
            # Every ingredient has nutrition, so calories are never missing.
            assert recipe["batch"]["nutrition"]["calories"] > 0
            assert recipe["method"]


def test_account_goal_recipes_use_ingredients_from_that_goals_pool():
    from food_format_recipes import _ACCOUNT_GOAL_PRESETS
    from account_goal_recipe_profiles import ACCOUNT_GOAL_RECIPE_PROFILES

    pools = {
        profile["goal_slug"]: set(profile["ingredient_pool"])
        for profile in ACCOUNT_GOAL_RECIPE_PROFILES.values()
    }
    # Bites need a sticky base (dates, nut butter), so they may use base
    # items only when a goal's pool has nothing that rolls into a bite.
    for food_format in ("overnight-oats", "breakfast-bowl"):
        for (goal, _variant), preset in _ACCOUNT_GOAL_PRESETS[
            food_format
        ].items():
            names = {
                item["nutrition_lookup_name"] for item in preset["ingredients"]
            }
            # At least one signature ingredient comes from the goal's own
            # smoothie pool (oats, nuts and dairy bases count when listed).
            assert names & pools[goal], (food_format, goal)


def test_account_goal_bowls_use_a_base_with_steps():
    from food_format_recipes import _ACCOUNT_GOAL_PRESETS

    for goal, _variant in _ACCOUNT_GOAL_PRESETS["breakfast-bowl"]:
        recipe = build_food_format_recipe(
            food_format="breakfast-bowl", goal=goal, timing="breakfast",
        )
        assert recipe["method"].startswith("Top the Greek yogurt")


def test_account_goal_names_have_no_health_claim_words():
    from food_format_recipes import _ACCOUNT_GOAL_PRESETS

    banned = ("heart", "gut", "glow", "energy", "protein", "light",
              "detox", "boost", "cure", "immune", "thyroid", "prenatal",
              "liver", "bone", "sugar", "vision", "stress", "weight",
              "iron", "joint", "cholesterol", "pressure")
    for presets in _ACCOUNT_GOAL_PRESETS.values():
        for preset in presets.values():
            name = preset["display_name"].lower()
            assert not any(word in name for word in banned), name


def test_build_another_on_an_account_goal_stays_on_its_one_recipe():
    first = build_food_format_recipe(
        food_format="energy-bites", goal="thyroid-support",
        timing="afternoon-snack", variant="a",
    )
    second = build_food_format_recipe(
        food_format="energy-bites", goal="thyroid-support",
        timing="afternoon-snack", variant="b",
    )
    assert second["display_name"] == first["display_name"]
    assert second["variant"] == "a"


def test_public_goal_list_is_unchanged():
    for food_format in FORMATS:
        assert get_format_goal_slugs(food_format) == PUBLIC_GOALS
