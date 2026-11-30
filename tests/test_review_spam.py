"""
اختبارات حماية التقييمات من السبام (روابط + Honeypot).

السبام الحقيقي لي وصل لقروب تيليغرام كان:
  الاسم: RichardNip — 5 نجوم — نص فيه رابط telegra.ph
"""

import pytest

from services.review_guard import contains_link


# ── الدالة لوحدها ──────────────────────────────────────────

@pytest.mark.parametrize("text", [
    "Read the news https://telegra.ph/Read-the-latest-news",
    "زور www.example.com",
    "ابعثلي على t.me/spammer",
    "telegra.ph/Win-a-150000000",
    "wa.me/213555000000",
    "اكسب من hello.xyz دابا",
])
def test_links_detected(text):
    assert contains_link(text) is True


@pytest.mark.parametrize("text", [
    "منتج مليح برك، التوصيل كان سريع",
    "الجودة ممتازة والتغليف مليح",
    "",
    None,
])
def test_normal_text_allowed(text):
    assert contains_link(text) is False


# ── تقييم المتجر ──────────────────────────────────────────

def _count_reviews(app):
    from models import Review
    with app.app_context():
        return Review.query.count()


def test_store_review_with_link_rejected(client, app):
    resp = client.post("/reviews", data={
        "author_name": "RichardNip", "rating": "5",
        "comment": "earn money https://telegra.ph/Read-the-news",
    }, follow_redirects=True)
    assert resp.status_code == 200
    assert _count_reviews(app) == 0


def test_store_review_link_in_name_rejected(client, app):
    client.post("/reviews", data={
        "author_name": "www.spam.com", "rating": "5", "comment": "مليح",
    })
    assert _count_reviews(app) == 0


def test_store_review_honeypot_silently_rejected(client, app):
    resp = client.post("/reviews", data={
        "author_name": "Bot", "rating": "5", "comment": "نص عادي",
        "website": "http://bot.example",
    }, follow_redirects=True)
    assert resp.status_code == 200
    assert _count_reviews(app) == 0


def test_store_review_honeypot_does_not_notify(client, app, monkeypatch):
    called = []
    import services.telegram as tg
    monkeypatch.setattr(tg, "notify_new_review",
                        lambda *a, **k: called.append(1))
    client.post("/reviews", data={
        "author_name": "Bot", "rating": "5", "comment": "x",
        "website": "filled",
    })
    assert called == []


def test_store_review_normal_still_works(client, app):
    client.post("/reviews", data={
        "author_name": "أمين", "rating": "5",
        "comment": "منتجات مليحة والتوصيل سريع",
    })
    assert _count_reviews(app) == 1


# ── تقييم المنتج ──────────────────────────────────────────

def test_product_review_with_link_rejected(client, app, seed):
    client.post(f"/product/{seed['product_slug']}/review", data={
        "author_name": "RichardNip", "rating": "5",
        "comment": "THE JACKPOT https://telegra.ph/Win-a-150000000",
    })
    assert _count_reviews(app) == 0


def test_product_review_honeypot_rejected(client, app, seed):
    client.post(f"/product/{seed['product_slug']}/review", data={
        "author_name": "Bot", "rating": "5", "comment": "مليح",
        "website": "x",
    })
    assert _count_reviews(app) == 0


def test_product_review_normal_still_works(client, app, seed):
    client.post(f"/product/{seed['product_slug']}/review", data={
        "author_name": "سمير", "rating": "4", "comment": "جودة مليحة",
    })
    assert _count_reviews(app) == 1
