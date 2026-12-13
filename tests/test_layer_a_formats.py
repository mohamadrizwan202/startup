"""Chia pudding, smoothie bowls, salad jars and wraps."""

import pytest

import recipe_calculator
import layer_a_presets as L
from food_format_recipes import (
    SUPPORTED_FORMATS,
    build_account_goal_food_format_recipe,
    build_food_format_recipe,
    build_personalized_food_format_recipe,
    get_format_goal_slugs,
    get_format_personalization_ingredient_options,
    get_format_timings,
)
from goal_preset_recipe import GoalPresetRecipeInputError
from test_food_format_recipes import NUTRITION, PUBLIC_GOALS, _lookup


@pytest.fixture(autouse=True)
def _stub_nutrition(monkeypatch):
    monkeypatch.setattr(
        recipe_calculator.nutrition_facts_repository,
        "get_nutrition_facts_exact",
        _lookup,
    )


def test_new_types_are_supported_with_their_meal_times():
    for food_format in L.LAYER_A_FORMATS:
        assert food_format in SUPPORTED_FORMATS
    assert get_format_timings("salad-jar") == ("lunch", "afternoon-snack", "dinner")
    assert get_format_timings("wrap") == ("breakfast", "lunch", "dinner")
    assert "lunch" not in get_format_timings("chia-pudding")
    assert get_format_timings("smoothie-bowl") == ("breakfast", "morning-snack", "afternoon-snack")


def test_every_ingredient_has_test_nutrition():
    names = {
        lookup
        for table in (L.PUBLIC, L.ACCOUNT)
        for recipes in table.values()
        for _name, items in recipes.values()
        for lookup, _grams in items
    }
    assert names <= set(NUTRITION), sorted(names - set(NUTRITION))


@pytest.mark.parametrize("food_format", L.LAYER_A_FORMATS)
def test_every_public_recipe_builds_at_every_offered_time(food_format):
    assert get_format_goal_slugs(food_format) == PUBLIC_GOALS
    for goal in PUBLIC_GOALS:
        for variant in ("a", "b"):
            for timing in get_format_timings(food_format):
                recipe = build_food_format_recipe(
                    food_format=food_format, goal=goal, timing=timing, variant=variant,
                )
                assert recipe["format"] == food_format
                lookups = [i["nutrition_lookup_name"] for i in recipe["ingredients"]]
                prep = L.prep_line(lookups)
                assert recipe["method"] == ((prep + " ") if prep else "") + L.METHODS[food_format]
                assert recipe["batch"]["nutrition"]["calories"] > 0


@pytest.mark.parametrize(
    ("food_format", "timing"),
    [("salad-jar", "breakfast"), ("wrap", "bedtime"), ("chia-pudding", "dinner"), ("smoothie-bowl", "lunch")],
)
def test_times_a_type_is_not_made_for_are_refused(food_format, timing):
    with pytest.raises(GoalPresetRecipeInputError, match="not offered at this time"):
        build_food_format_recipe(food_format=food_format, goal="gut-health", timing=timing)


def test_wraps_keep_one_tortilla_at_every_time():
    amounts = set()
    for timing in get_format_timings("wrap"):
        recipe = build_food_format_recipe(food_format="wrap", goal="muscle-health", timing=timing)
        tortilla = next(i for i in recipe["ingredients"] if i["id"] == "whole-wheat-tortilla")
        amounts.add(round(tortilla["amount"], 1))
    assert amounts == {60.0}


def test_salad_jars_scale_down_for_a_snack():
    lunch = build_food_format_recipe(food_format="salad-jar", goal="gut-health", timing="lunch")
    snack = build_food_format_recipe(food_format="salad-jar", goal="gut-health", timing="afternoon-snack")
    assert snack["batch"]["weight_g"] < lunch["batch"]["weight_g"]


def test_saved_account_goals_get_new_types_too():
    recipe = build_account_goal_food_format_recipe(
        food_format="salad-jar", category_value="Thyroid Health", timing="lunch",
    )
    assert recipe["display_name"] == "Tuna Tomato Cashew Salad Jar"
    assert recipe["preset_contract"]["account_goal_profile"] is True


def test_prenatal_recipes_have_no_tuna():
    for food_format in L.LAYER_A_FORMATS:
        _name, items = L.ACCOUNT[food_format]["prenatal-support"]
        assert "canned tuna" not in {lookup for lookup, _ in items}


def test_salad_jar_can_be_personalized_and_offers_its_own_ingredients():
    options = get_format_personalization_ingredient_options(
        food_format="salad-jar", goal="gut-health", timing="lunch", variant="a",
    )
    ids = {item["id"] for item in options["ingredients"]}
    assert "olive-oil" in ids and "canned-chickpeas" in ids
    assert "oats" not in ids  # not a salad jar ingredient
    recipe = build_personalized_food_format_recipe(
        food_format="salad-jar",
        goal="gut-health",
        timing="lunch",
        variant="a",
        ingredient_selections=[
            {"id": "olive-oil", "amount": 10},
            {"id": "canned-chickpeas", "amount": 120},
            {"id": "cucumber", "amount": 80},
            {"id": "spinach", "amount": 40},
        ],
    )
    assert recipe["display_name"].endswith("Salad Jar")
    assert recipe["batch"]["weight_g"] == pytest.approx(250)


def test_canned_items_are_named_as_bought_and_prepped_in_method():
    import layer_a_presets as layer_a
    from food_format_recipes import _method_for, _find_preset

    for lookup in ("canned chickpeas", "canned black beans", "canned kidney beans", "canned tuna"):
        name = layer_a.DISPLAY_NAMES[lookup].lower()
        assert "drained" not in name and "rinse" not in name

    preset = {"ingredients": ({"nutrition_lookup_name": "canned tuna"},
                              {"nutrition_lookup_name": "canned chickpeas"},
                              {"nutrition_lookup_name": "spinach"})}
    method = _method_for(layer_a.SALAD_JAR, preset)
    assert method.startswith("Drain and rinse the beans. Drain the tuna. Layer")

    plain = {"ingredients": ({"nutrition_lookup_name": "spinach"},)}
    assert _method_for(layer_a.WRAP, plain) == layer_a.METHODS[layer_a.WRAP]
