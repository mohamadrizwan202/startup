"""Content Studio: AI-written social content grounded in real recipe numbers.

Flow: pick a recipe from the app's own builders -> pull its facts ->
ask an AI model (Gemini or Anthropic) for an Instagram post and a Reel
script -> fact-check every number and phrase against the recipe.

A draft that fails the check is retried once with the problems listed,
and is still returned (marked not ok) so the admin can see why.

Designed around a "brand" so the same engine can later write for a café
using its own menu items.
"""

from __future__ import annotations

import json
import os
import random
import re
import urllib.error
import urllib.request

FORMAT_LABELS = {
    "smoothie": "Smoothie",
    "overnight-oats": "Overnight oats",
    "breakfast-bowl": "Breakfast bowl",
    "energy-bites": "Energy bites",
    "chia-pudding": "Chia pudding",
    "smoothie-bowl": "Smoothie bowl",
    "salad-jar": "Salad jar",
    "wrap": "Wrap",
}
GOAL_LABELS = {
    "brain-focus": "Brain Focus",
    "energy-stamina": "Energy & Stamina",
    "gut-health": "Gut Health",
    "heart-support": "Heart Support",
    "muscle-health": "Muscle Health",
    "skin-glow": "Skin Glow",
}
TIMING_LABELS = {
    "breakfast": "breakfast",
    "morning-snack": "a morning snack",
    "lunch": "lunch",
    "afternoon-snack": "an afternoon snack",
    "dinner": "dinner",
    "bedtime": "a bedtime snack",
}
TONES = {
    "friendly": "warm, friendly and simple, like a friend sharing a recipe",
    "energetic": "upbeat and punchy, short sentences",
    "calm": "calm and practical, no hype",
}

PUREFYUL_BRAND = {
    "name": "PureFyul",
    "handle": "@purefyul",
    "url": "purefyul.com",
    "about": "a free recipe builder that makes no-cook recipes in grams with nutrition facts",
}

# Words and phrases a draft must never use: health/medical claims,
# religious food claims, and diet hype.
BANNED_PHRASES = (
    "halal", "haram", "kosher",
    "cure", "cures", "treat ", "treats ", "treatment", "heal", "heals",
    "prevent", "prevents", "disease", "diabetes", "cancer", "doctor",
    "clinically", "proven", "guarantee", "detox", "cleanse",
    "fat burn", "burn fat", "lose weight", "weight loss", "boost immunity",
    "immune boost", "anti-inflammatory", "superfood",
)
# Common food brands; drafts must use generic ingredient names.
BANNED_BRANDS = (
    "starbucks", "chobani", "fage", "oikos", "nutella", "oreo", "quaker",
    "kind bar", "clif", "silk", "califia", "oatly", "chiquita", "dole",
    "nestle", "nestlé", "kellogg", "general mills", "trader joe", "whole foods",
    "costco", "kirkland", "optimum nutrition", "premier protein",
)
MAX_HASHTAGS = 15
CAPTION_MAX_CHARS = 2200


class ContentStudioError(RuntimeError):
    """Raised when content cannot be generated (no key, bad response)."""


# ---------------------------------------------------------------- recipe

def available_formats():
    from food_format_recipes import SUPPORTED_FORMATS
    return tuple(f for f in SUPPORTED_FORMATS if f in FORMAT_LABELS)


def goals_for(food_format):
    from food_format_recipes import SMOOTHIE, get_format_goal_slugs
    if food_format == SMOOTHIE:
        return tuple(GOAL_LABELS)
    return tuple(g for g in get_format_goal_slugs(food_format) if g in GOAL_LABELS)


def pick_recipe(*, food_format=None, goal=None, timing=None, variant="a", rng=None):
    """Build one real recipe with the app's own builders.

    Any of format/goal/timing left empty is chosen at random.
    """
    from food_format_recipes import SMOOTHIE, build_food_format_recipe
    from goal_preset_recipe import build_goal_preset_recipe

    rng = rng or random.Random()
    food_format = food_format or rng.choice(available_formats())
    if food_format not in FORMAT_LABELS:
        raise ContentStudioError("Unknown recipe type")
    goals = goals_for(food_format)
    goal = goal or rng.choice(goals)
    if goal not in goals:
        raise ContentStudioError("That goal isn't available for this recipe type")
    timing = timing or rng.choice(tuple(TIMING_LABELS))
    if timing not in TIMING_LABELS:
        raise ContentStudioError("Unknown time of day")

    if food_format == SMOOTHIE:
        recipe = build_goal_preset_recipe(goal=goal, timing=timing, variant=variant)
    else:
        recipe = build_food_format_recipe(
            food_format=food_format, goal=goal, timing=timing, variant=variant
        )
    recipe["format"] = food_format
    recipe["goal"] = goal
    recipe["timing"] = timing
    return recipe


def _round1(x):
    return round(float(x or 0), 1)


def _whole(x):
    """Round half up, like the app's displays (76.5 -> 77)."""
    return int(float(x or 0) + 0.5)


def recipe_facts(recipe):
    """The only facts a draft is allowed to state."""
    batch = recipe.get("batch") or {}
    n = batch.get("nutrition") or {}
    ingredients = []
    for ing in recipe.get("ingredients") or []:
        grams = ing.get("weight_g", ing.get("amount"))
        if grams is None:
            continue
        ingredients.append({
            "name": ing.get("display_name") or ing.get("id") or "",
            "grams": _whole(grams),
        })
    ingredients.sort(key=lambda i: -i["grams"])
    food_format = recipe.get("format") or ""
    return {
        "name": recipe.get("display_name") or "",
        "format": food_format,
        "format_label": FORMAT_LABELS.get(food_format, food_format),
        "goal": recipe.get("goal") or "",
        "goal_label": GOAL_LABELS.get(recipe.get("goal") or "", ""),
        "timing": recipe.get("timing") or "",
        "timing_label": TIMING_LABELS.get(recipe.get("timing") or "", ""),
        "weight_g": _whole(batch.get("weight_g")),
        "calories": _whole(n.get("calories")),
        "protein_g": _round1(n.get("protein")),
        "carbs_g": _round1(n.get("carbs")),
        "fat_g": _round1(n.get("fat")),
        "fiber_g": _round1(n.get("fiber")),
        "sugar_g": _round1(n.get("sugar")),
        "ingredients": ingredients,
        "method": (recipe.get("method") or "").strip(),
    }


# ---------------------------------------------------------------- prompt

OUTPUT_SHAPE = {
    "caption": "Instagram caption, 60-150 words, line breaks allowed, ends with a call to action to build it at the brand url",
    "hashtags": ["5 to 12 relevant hashtags, each starting with #"],
    "reel": {
        "hook": "first line on screen, under 10 words",
        "beats": ["3 short on-screen beats showing the recipe"],
        "cta": "closing line with the brand url",
    },
    "alt_text": "one sentence describing the finished food for screen readers",
}


def build_prompt(facts, *, brand=None, tone="friendly", feedback=None):
    brand = brand or PUREFYUL_BRAND
    tone_text = TONES.get(tone, TONES["friendly"])
    system = (
        f"You write social media content for {brand['name']} ({brand['handle']}), "
        f"{brand['about']}. Write in plain, simple English. Tone: {tone_text}.\n"
        "Rules you must follow:\n"
        "1. Use ONLY the facts in RECIPE_FACTS. Never invent numbers. If you state a number, "
        "copy it exactly (calories as a whole number, grams as given).\n"
        "2. No health or medical claims: do not say a food cures, treats, prevents, heals, "
        "detoxes, burns fat, boosts immunity or causes weight loss. The goal name is just the "
        "name of a recipe collection; do not promise results.\n"
        "3. No religious food claims (no halal, kosher or similar words).\n"
        "4. No brand names. Use generic ingredient names only.\n"
        "5. No percentages, no prices, no comparisons to other businesses.\n"
        f"6. The only link or website you may mention is {brand['url']}.\n"
        "7. Reply with JSON only, matching OUTPUT_SHAPE exactly. No markdown."
    )
    user = (
        "RECIPE_FACTS:\n" + json.dumps(facts, ensure_ascii=False, indent=1)
        + "\n\nOUTPUT_SHAPE:\n" + json.dumps(OUTPUT_SHAPE, ensure_ascii=False, indent=1)
    )
    if feedback:
        user += (
            "\n\nYour last draft broke these rules. Fix every one:\n- "
            + "\n- ".join(feedback)
        )
    return system, user


# ---------------------------------------------------------------- models

_GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
_ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
_TIMEOUT = 30


def configured_provider():
    """'gemini' if a Gemini key is set, else 'anthropic' if that key is set."""
    wanted = (os.getenv("CONTENT_AI_PROVIDER") or "").strip().lower()
    have_gemini = bool((os.getenv("GEMINI_API_KEY") or "").strip())
    have_anthropic = bool((os.getenv("ANTHROPIC_API_KEY") or "").strip())
    if wanted == "gemini" and have_gemini:
        return "gemini"
    if wanted == "anthropic" and have_anthropic:
        return "anthropic"
    if have_gemini:
        return "gemini"
    if have_anthropic:
        return "anthropic"
    return None


def _post_json(url, payload, headers):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=True).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise ContentStudioError(f"The AI service returned an error ({exc.code})") from exc
    except (OSError, TimeoutError, ValueError) as exc:
        raise ContentStudioError("The AI service could not be reached") from exc


def _call_gemini(system, user):
    key = (os.getenv("GEMINI_API_KEY") or "").strip()
    model = (os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite").strip()
    data = _post_json(
        _GEMINI_URL.format(model=model),
        {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {"temperature": 0.8, "responseMimeType": "application/json"},
        },
        {"x-goog-api-key": key},
    )
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError) as exc:
        raise ContentStudioError("The AI response was empty") from exc


def _call_anthropic(system, user):
    key = (os.getenv("ANTHROPIC_API_KEY") or "").strip()
    model = (os.getenv("CONTENT_ANTHROPIC_MODEL") or "claude-haiku-4-5-20251001").strip()
    data = _post_json(
        _ANTHROPIC_URL,
        {
            "model": model,
            "max_tokens": 1200,
            "temperature": 0.8,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        },
        {"X-Api-Key": key, "Anthropic-Version": "2023-06-01"},
    )
    try:
        return "".join(b.get("text", "") for b in data["content"] if b.get("type") == "text")
    except (KeyError, TypeError) as exc:
        raise ContentStudioError("The AI response was empty") from exc


def call_model(system, user, provider=None):
    provider = provider or configured_provider()
    if provider == "gemini":
        return _call_gemini(system, user)
    if provider == "anthropic":
        return _call_anthropic(system, user)
    raise ContentStudioError("No AI key is set. Add GEMINI_API_KEY in Render to turn this on.")


# ---------------------------------------------------------------- output

def parse_draft(text):
    text = (text or "").strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ContentStudioError("The AI did not return a draft")
    try:
        raw = json.loads(text[start:end + 1])
    except ValueError as exc:
        raise ContentStudioError("The AI returned a draft that could not be read") from exc
    reel = raw.get("reel") if isinstance(raw.get("reel"), dict) else {}
    tags = raw.get("hashtags") if isinstance(raw.get("hashtags"), list) else []
    tags = [t.strip() if str(t).strip().startswith("#") else "#" + str(t).strip().lstrip("#")
            for t in tags if str(t).strip()]
    beats = reel.get("beats") if isinstance(reel.get("beats"), list) else []
    return {
        "caption": str(raw.get("caption") or "").strip(),
        "hashtags": tags,
        "reel": {
            "hook": str(reel.get("hook") or "").strip(),
            "beats": [str(b).strip() for b in beats if str(b).strip()],
            "cta": str(reel.get("cta") or "").strip(),
        },
        "alt_text": str(raw.get("alt_text") or "").strip(),
    }


def _draft_text(draft):
    parts = [draft["caption"], " ".join(draft["hashtags"]), draft["reel"]["hook"],
             *draft["reel"]["beats"], draft["reel"]["cta"], draft["alt_text"]]
    return "\n".join(parts)


_NUTRIENTS = {
    "protein": "protein_g", "fiber": "fiber_g", "fibre": "fiber_g", "carbs": "carbs_g",
    "carbohydrates": "carbs_g", "fat": "fat_g", "sugar": "sugar_g", "sugars": "sugar_g",
}


def check_draft(draft, facts, *, brand=None):
    """Return a list of problems. An empty list means the draft passes."""
    brand = brand or PUREFYUL_BRAND
    problems = []
    text = _draft_text(draft)
    low = text.lower()

    if not draft["caption"]:
        problems.append("The caption is empty.")
    if len(draft["caption"]) > CAPTION_MAX_CHARS:
        problems.append("The caption is longer than Instagram allows.")
    if len(draft["hashtags"]) > MAX_HASHTAGS:
        problems.append(f"Use at most {MAX_HASHTAGS} hashtags.")
    if len(draft["reel"]["beats"]) < 3:
        problems.append("The Reel script needs 3 beats.")

    padded = f" {low} "
    for phrase in BANNED_PHRASES:
        if re.search(r"(?<![a-z])" + re.escape(phrase.strip()) + r"(?![a-z])", padded):
            problems.append(f'Do not use the word "{phrase.strip()}".')
    for b in BANNED_BRANDS:
        if b in low:
            problems.append(f'Do not name the brand "{b}".')
    if "%" in text or re.search(r"\bpercent\b", low):
        problems.append("Do not use percentages.")
    if re.search(r"[$€£]\s?\d", text):
        problems.append("Do not mention prices.")

    for url in re.findall(r"(?:https?://)?(?:www\.)?([a-z0-9-]+\.[a-z]{2,}(?:/[^\s)]*)?)", low):
        if not url.startswith(brand["url"]):
            problems.append(f"The only website allowed is {brand['url']} (found {url}).")

    kcal = facts["calories"]
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(?:kcal|calories|cals?)\b", low):
        if abs(float(m.group(1)) - kcal) > 1:
            problems.append(f"{m.group(1)} calories is wrong: the recipe has {kcal}.")

    nutrient_hits = set()
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(?:g|grams?)\s+(?:of\s+)?([a-z]+)", low):
        word = m.group(2)
        if word in _NUTRIENTS:
            nutrient_hits.add(m.span())
            true = facts[_NUTRIENTS[word]]
            if abs(float(m.group(1)) - true) > 0.6:
                problems.append(f"{m.group(1)} g {word} is wrong: the recipe has {true} g.")
    for m in re.finditer(r"\b(protein|fiber|fibre|carbs|fat|sugar)\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*(?:g|grams?)\b", low):
        true = facts[_NUTRIENTS[m.group(1)]]
        if abs(float(m.group(2)) - true) > 0.6:
            problems.append(f"{m.group(1)} {m.group(2)} g is wrong: the recipe has {true} g.")

    allowed_grams = {i["grams"] for i in facts["ingredients"]} | {facts["weight_g"]}
    allowed_grams |= {facts[k] for k in ("protein_g", "carbs_g", "fat_g", "fiber_g", "sugar_g")}
    allowed_grams |= {round(facts[k]) for k in ("protein_g", "carbs_g", "fat_g", "fiber_g", "sugar_g")}
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(?:g|grams?)\b", low):
        if any(s[0] <= m.start() < s[1] for s in nutrient_hits):
            continue
        val = float(m.group(1))
        if not any(abs(val - a) <= 1 for a in allowed_grams):
            problems.append(f"{m.group(1)} g does not match any amount in the recipe.")

    seen, unique = set(), []
    for p in problems:
        if p not in seen:
            seen.add(p)
            unique.append(p)
    return unique


def generate(*, food_format=None, goal=None, timing=None, tone="friendly",
             brand=None, provider=None, rng=None, recipe=None):
    """Make one Instagram post + Reel script for a real recipe, fact-checked."""
    provider = provider or configured_provider()
    if not provider:
        raise ContentStudioError("No AI key is set. Add GEMINI_API_KEY in Render to turn this on.")
    recipe = recipe or pick_recipe(food_format=food_format, goal=goal, timing=timing, rng=rng)
    facts = recipe_facts(recipe)
    system, user = build_prompt(facts, brand=brand, tone=tone)
    draft = parse_draft(call_model(system, user, provider))
    problems = check_draft(draft, facts, brand=brand)
    attempts = 1
    if problems:
        system, user = build_prompt(facts, brand=brand, tone=tone, feedback=problems)
        draft = parse_draft(call_model(system, user, provider))
        problems = check_draft(draft, facts, brand=brand)
        attempts = 2
    return {
        "ok": not problems,
        "problems": problems,
        "attempts": attempts,
        "provider": provider,
        "facts": facts,
        "draft": draft,
    }
