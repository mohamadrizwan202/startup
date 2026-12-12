"""Personalization for overnight oats, breakfast bowls and energy bites."""

import pytest

import recipe_calculator
from food_format_recipes import (
    build_food_format_recipe,
    build_personalized_food_format_recipe,
    decode_snapshot_variant,
    encode_snapshot_variant,
    get_format_personalization_ingredient_options,
)
from goal_preset_recipe import GoalPresetRecipeInputError
from test_food_format_recipes import _lookup


@pytest.fixture(autouse=True)
def _stub_nutrition(monkeypatch):
    monkeypatch.setattr(
        recipe_calculator.nutrition_facts_repository,
        "get_nutrition_facts_exact",
        _lookup,
    )


# Kefir Raspberry Chia Overnight Oats (gut-health, variant a)
OATS_EDIT = [
    {"id": "oats", "amount": 40.0},
    {"id": "kefir", "amount": 150.0},
    {"id": "chia-seed", "amount": 10.0},
    {"id": "raspberry", "amount": 80.0},
]


def test_personalized_oats_use_exact_amounts_without_rescaling():
    recipe = build_personalized_food_format_recipe(
        food_format="overnight-oats",
        goal="gut-health",
        timing="breakfast",
        variant="a",
        ingredient_selections=OATS_EDIT,
    )

    assert recipe["format"] == "overnight-oats"
    assert recipe["display_name"] == "Gut Health Overnight Oats"
    assert recipe["method"].startswith("Stir everything together")
    assert [item["id"] for item in recipe["ingredients"]] == [
        "oats", "kefir", "chia-seed", "raspberry",
    ]
    assert [item["amount"] for item in recipe["ingredients"]] == [
        40.0, 150.0, 10.0, 80.0,
    ]
    assert all(item["unit"] == "g" for item in recipe["ingredients"])
    assert recipe["batch"]["weight_g"] == pytest.approx(280.0)
    # 40 g oats alone is 155.6 kcal; the batch must include every item.
    expected_kcal = (40 * 389 + 150 * 43 + 10 * 486 + 80 * 52) / 100
    assert recipe["batch"]["nutrition"]["calories"] == pytest.approx(
        expected_kcal, rel=1e-3,
    )
    contract = recipe["preset_contract"]
    assert contract["personalized"] is True
    assert contract["format"] == "overnight-oats"
    assert contract["timing_target_applied"] is False
    assert contract["goal_alignment"] == "goal_aligned"


def test_adding_an_off_goal_ingredient_makes_a_custom_recipe():
    recipe = build_personalized_food_format_recipe(
        food_format="overnight-oats",
        goal="gut-health",
        timing="breakfast",
        variant="a",
        ingredient_selections=OATS_EDIT + [{"id": "walnuts", "amount": 10.0}],
    )

    assert recipe["display_name"] == "Custom Overnight Oats"
    assert recipe["preset_contract"]["goal_alignment"] == "custom"
    assert recipe["preset_contract"]["outside_goal_ingredient_ids"] == [
        "walnuts",
    ]


@pytest.mark.parametrize(
    ("food_format", "goal", "noun", "method_start"),
    [
        ("breakfast-bowl", "gut-health", "Bowl", "Stir the chia seeds"),
        ("energy-bites", "brain-focus", "Bites", "Mix everything"),
    ],
)
def test_bowls_and_bites_keep_their_format_and_method(
    food_format, goal, noun, method_start,
):
    base = build_food_format_recipe(
        food_format=food_format, goal=goal, timing="morning-snack",
    )
    selections = [
        {"id": item["id"], "amount": round(item["amount"], 1)}
        for item in base["ingredients"]
    ]

    recipe = build_personalized_food_format_recipe(
        food_format=food_format,
        goal=goal,
        timing="morning-snack",
        variant=base["variant"],
        ingredient_selections=selections,
    )

    assert recipe["format"] == food_format
    assert recipe["display_name"].endswith(noun)
    assert recipe["method"].startswith(method_start)
    assert [item["amount"] for item in recipe["ingredients"]] == [
        selection["amount"] for selection in selections
    ]


def test_smoothie_only_ingredients_are_rejected_for_oats():
    with pytest.raises(GoalPresetRecipeInputError, match="not supported"):
        build_personalized_food_format_recipe(
            food_format="overnight-oats",
            goal="gut-health",
            timing="breakfast",
            variant="a",
            ingredient_selections=OATS_EDIT + [
                {"id": "spinach", "amount": 30.0},
            ],
        )


def test_personalized_formats_need_three_ingredients():
    with pytest.raises(GoalPresetRecipeInputError, match="at least 3"):
        build_personalized_food_format_recipe(
            food_format="energy-bites",
            goal="brain-focus",
            timing="morning-snack",
            variant="a",
            ingredient_selections=[
                {"id": "oats", "amount": 16.0},
                {"id": "dates", "amount": 10.0},
            ],
        )


def test_duplicate_and_invalid_amounts_are_rejected():
    with pytest.raises(GoalPresetRecipeInputError, match="duplicate"):
        build_personalized_food_format_recipe(
            food_format="overnight-oats",
            goal="gut-health",
            timing="breakfast",
            variant="a",
            ingredient_selections=OATS_EDIT + [OATS_EDIT[0]],
        )
    with pytest.raises(GoalPresetRecipeInputError, match="positive"):
        build_personalized_food_format_recipe(
            food_format="overnight-oats",
            goal="gut-health",
            timing="breakfast",
            variant="a",
            ingredient_selections=[
                {"id": "oats", "amount": 0},
                {"id": "kefir", "amount": 100},
                {"id": "raspberry", "amount": 50},
            ],
        )


def test_unknown_format_is_rejected():
    with pytest.raises(GoalPresetRecipeInputError, match="unsupported format"):
        build_personalized_food_format_recipe(
            food_format="pancakes",
            goal="gut-health",
            timing="breakfast",
            variant="a",
            ingredient_selections=OATS_EDIT,
        )


def test_format_options_offer_only_that_formats_ingredients():
    options = get_format_personalization_ingredient_options(
        food_format="overnight-oats",
        goal="gut-health",
        timing="morning-snack",
        variant="a",
    )

    ids = {item["id"] for item in options["ingredients"]}
    assert "oats" in ids and "kefir" in ids
    assert "spinach" not in ids  # smoothie-only
    assert "dates" not in ids  # bites-only
    assert options["format"] == "overnight-oats"
    assert options["timing"] == "morning-snack"
    assert set(options["goal_aligned_ingredient_ids"]) >= {
        "oats", "kefir", "chia-seed", "raspberry",
    }

    by_id = {item["id"]: item for item in options["ingredients"]}
    # The current recipe at a 150 g snack portion: oats are 45 of 297 parts
    # (22.7 g), shown as a friendly 23 g, the same as the live result card.
    assert by_id["oats"]["amount_source"] == "current_reviewed_recipe_component"
    assert by_id["oats"]["amount"] == pytest.approx(23.0)
    assert by_id["walnuts"]["amount_source"] == (
        "other_goal_reviewed_recipe_component"
    )
    assert all(item["unit"] == "g" for item in options["ingredients"])


def test_snapshot_variant_round_trip_keeps_smoothies_unchanged():
    assert encode_snapshot_variant("smoothie", "b") == "b"
    assert encode_snapshot_variant(None, "a") == "a"
    assert decode_snapshot_variant("b") == ("smoothie", "b")

    stored = encode_snapshot_variant("energy-bites", "a")
    assert stored == "energy-bites/a"
    assert decode_snapshot_variant(stored) == ("energy-bites", "a")
    # An unknown prefix is never treated as a format.
    assert decode_snapshot_variant("pancakes/a") == ("smoothie", "pancakes/a")
