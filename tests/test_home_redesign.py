import json
import os
import re
import tempfile
from pathlib import Path


for key in (
    "DATABASE_URL",
    "DATABASE_URL_RUNTIME",
    "DATABASE_URL_MIGRATE",
    "STRIPE_SECRET_KEY",
    "STRIPE_PUBLISHABLE_KEY",
    "STRIPE_WEBHOOK_SECRET",
    "STRIPE_PRO_MONTHLY_PRICE_ID",
    "REDIS_URL",
    "RENDER",
):
    os.environ[key] = ""

os.environ["ANTHROPIC_API_KEY"] = "test-only"
os.environ["DB_USE_RUNTIME_ROLE"] = "0"
os.environ["RUN_SCHEMA"] = "0"
os.environ["PF_DISABLE_RATELIMIT"] = "1"
os.environ["ENABLE_INTERNAL_ROUTES"] = "0"
os.environ["SECRET_KEY"] = "purefyul-home-tests-only"
os.environ["ENVIRONMENT"] = "test"
os.environ["FLASK_DEBUG"] = "0"

import db  # noqa: E402

_TEST_TMPDIR = tempfile.TemporaryDirectory()
db.DB_PATH = Path(_TEST_TMPDIR.name) / "home_test.sqlite3"
db.USE_POSTGRES = False

import startup_recovered as appmod  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def _home():
    client = appmod.app.test_client()
    resp = client.get("/recipe-builder")   # the homepage until Dec 2026
    assert resp.status_code == 200
    return resp, resp.get_data(as_text=True)


def test_home_renders_new_design_and_seo():
    resp, html = _home()
    assert "<title>Healthy Recipe Builder with Nutrition Facts | PureFyul</title>" in html
    assert html.count("<h1") == 1
    for phrase in ("Healthy", "no-cook", "built around your goal.", "Chia pudding", "Salad jars", "Wraps", "Smoothie bowls"):
        assert phrase in html
    assert 'href="/app"' in html
    assert 'id="types"' in html and 'id="how"' in html and 'id="faq"' in html


def test_home_faq_jsonld_matches_visible_faq():
    _, html = _home()
    blocks = re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S)
    faq = [json.loads(b) for b in blocks if '"FAQPage"' in b]
    assert faq, "FAQPage JSON-LD missing"
    data = faq[0]
    names = [q["name"] for q in data["mainEntity"]]
    assert len(names) == 9
    for name in names:
        assert f"<summary>{name}</summary>" in html


def test_home_inline_scripts_have_nonce():
    _, html = _home()
    for tag in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>", html):
        assert "nonce=" in tag, tag


def test_home_no_text_lost_to_dict_method_names():
    _, html = _home()
    assert "Stir everything together tonight" in html
    assert "Oat milk 120 g" in html
    assert "built-in method" not in html


def test_home_assets_exist():
    for rel in (
        "static/css/home.css",
        "static/js/home.js",
        "static/fonts/home/Inter-Regular.woff",
        "static/fonts/home/Inter-SemiBold.woff",
        "static/fonts/home/Inter-Bold.woff",
        "static/fonts/home/InstrumentSerif-Italic.woff",
    ):
        assert (ROOT / rel).is_file(), rel


def test_home_nav_shows_login_for_guests():
    _, html = _home()
    nav = html.split('id="h-nav-links"', 1)[1].split("</div>", 1)[0]
    assert "Log in" in nav
    assert "Example menu" in nav and "Send us your menu" in html
    assert "Log out" not in nav


def test_home_template_shows_signed_in_email():
    tpl = (ROOT / "templates" / "_site_header.html").read_text()
    member = tpl.split("{% if current_user.is_authenticated %}", 1)[1].split("{% else %}", 1)[0]
    assert "Signed in as" in member
    assert "acct_email" in member
    assert "url_for('logout')" in member


def test_about_page_uses_new_design():
    client = appmod.app.test_client()
    resp = client.get("/about")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "About PureFyul: Free Healthy Recipe Builder with Nutrition Facts" in html
    assert "<b>8</b><span>no-cook recipe types</span>" in html
    assert "Personalize any recipe" in html and "Personalize smoothies" not in html
    assert html.count("<h1") == 1
    assert 'class="h-hdr"' in html and 'class="h-foot"' in html
    assert "Built from" in html and "Mohammed" in html
    for tag in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>", html):
        if "ld+json" in tag:
            continue
        assert "nonce=" in tag, tag


def test_login_page_keeps_form_contract():
    client = appmod.app.test_client()
    resp = client.get("/login?next=/recipes")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'method="POST"' in html and 'action="/login"' in html
    assert 'name="csrf_token"' in html
    assert 'name="next"' in html
    assert 'name="email"' in html and 'autocomplete="email"' in html
    assert 'name="password"' in html and 'autocomplete="current-password"' in html
    assert 'href="/forgot-password"' in html
    assert 'class="h-hdr"' in html
    assert html.count("feedback.js") == 1


def test_register_page_keeps_form_contract(monkeypatch):
    fake_catalog = [
        {"value": v, "label": v}
        for v in ("Skin Health", "Brain Health", "Heart Health", "Bone Health",
                  "Eye Health", "Liver Health", "Joint Health", "Immune System")
    ]
    monkeypatch.setattr(appmod, "_get_account_health_goal_catalog", lambda *a, **k: fake_catalog)
    client = appmod.app.test_client()
    resp = client.get("/register")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'method="POST"' in html and 'action="/register"' in html
    for name in ('name="csrf_token"', 'name="next"', 'name="email"', 'name="password"', 'name="confirm_password"'):
        assert name in html, name
    assert 'id="account-health-goal-picker"' in html
    assert 'id="health-goal-selection-status"' in html
    assert 'data-required-count="6"' in html
    assert html.count('name="health_goals"') >= 6
    assert "register-health-goals.js" in html
    assert 'type="submit"' in html
    assert html.count("feedback.js") == 1


def test_pricing_page_new_design_and_seo():
    client = appmod.app.test_client()
    resp = client.get("/pricing")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "PureFyul Pricing: Free Recipe Builder, Pro for $7.99/month" in html
    assert html.count("<h1") == 1
    assert 'class="h-hdr"' in html and 'class="h-foot"' in html
    assert "Log in to upgrade" in html
    assert "overnight oats" in html and "energy bites" in html
    assert "chia pudding" in html and "salad jars" in html
    assert "Unlimited personalized recipes" in html
    blocks = re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S)
    faq = [json.loads(b) for b in blocks if '"FAQPage"' in b]
    assert faq and len(faq[0]["mainEntity"]) == 7


def test_contact_page_keeps_form_contract():
    client = appmod.app.test_client()
    resp = client.get("/contact")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Contact PureFyul: Support, Feedback and Content Corrections" in html
    assert html.count("<h1") == 1
    assert 'method="POST"' in html and 'action="/contact"' in html
    for name in ('name="csrf_token"', 'name="company"', 'name="name"', 'name="email"', 'name="subject"', 'name="message"'):
        assert name in html, name
    for value in ("support", "feedback", "general", "business", "other"):
        assert f'<option value="{value}"' in html, value
    assert 'minlength="10"' in html
    assert "pf_contact_topic" in html
    assert 'class="h-hdr"' in html
    for tag in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>", html):
        if "ld+json" in tag:
            continue
        assert "nonce=" in tag, tag


def test_blog_templates_use_shared_seo_head_only():
    for name in ("index.html", "post.html"):
        tpl = (ROOT / "templates" / "blog" / name).read_text()
        assert '{% include "_seo_head.html" %}' in tpl, name
        assert "<title>" not in tpl, name
        assert 'name="description"' not in tpl, name
        assert 'rel="canonical"' not in tpl, name
        assert "onclick=" not in tpl, name
        assert "fonts.googleapis.com" not in tpl, name
        assert '{% include "_site_header.html" %}' in tpl, name
    post = (ROOT / "templates" / "blog" / "post.html").read_text()
    assert '{% set og_type = "article" %}' in post
    assert '"@type": "Article"' in post and '"@type": "BreadcrumbList"' in post
    assert "post.body_html | safe" in post


def test_home_has_web_application_structured_data():
    _, html = _home()
    blocks = re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S)
    apps = [json.loads(b) for b in blocks if '"WebApplication"' in b]
    assert apps, "WebApplication JSON-LD missing"
    offers = {o["name"]: o["price"] for o in apps[0]["offers"]}
    assert offers == {"Free": "0", "Pro": "7.99"}


def test_home_shows_new_features():
    _, html = _home()
    assert "Eight no-cook recipe types." in html
    assert 'id="h-perso-title"' in html and "Your first 3 personalized recipes are free." in html
    assert 'id="h-biz-title"' in html and 'href="/contact"' in html
    assert html.count('class="h-type__new"') == 4
