"""
حماية التقييمات من السبام — مكان واحد للقواعد.

⚠️ علاش ملف مستقل؟
نفس الفحص يخدم فتقييم المتجر وتقييم المنتج. لو كتبناه مرتين،
يجي يوم نعدّلو فواحد وننساو الآخر.

القواعد:
  1. Honeypot: حقل مخفي (website) — الإنسان ما يشوفوش، البوت يعمّرو.
  2. ممنوع الروابط فالاسم وفالتعليق.

⚠️ الرفض الصامت: كي نكتشفو بوت، نرجعو «شكرًا» عادي بلا ما نحفظ
ولا نبعث إشعار تيليغرام. هكذا البوت يظن نجح ومايغيّرش أسلوبو.
"""

import re

# اسم الحقل المخفي — لازم يكون نفسو فالقوالب (templates)
HONEYPOT_FIELD = "website"

# نمط يكشف الروابط بأشكالها: http، www، t.me، telegra.ph، أو أي دومين
LINK_PATTERN = re.compile(
    r"(https?://|www\.|t\.me|telegra\.ph|wa\.me|bit\.ly"
    r"|\b[a-z0-9\-]+\.(com|net|org|ph|me|io|ru|xyz|info|top|site|online|link|cc|dz)\b)",
    re.IGNORECASE,
)


def contains_link(text) -> bool:
    """يرجع True إذا النص فيه رابط."""
    return bool(LINK_PATTERN.search(text or ""))


def honeypot_triggered(form) -> bool:
    """يرجع True إذا الحقل المخفي معمّر (يعني بوت)."""
    return bool((form.get(HONEYPOT_FIELD) or "").strip())


def check_review(form, name: str, comment: str) -> str:
    """
    يفحص التقييم ويرجع:
      "ok"    → عادي، كمّل
      "bot"   → Honeypot معمّر: رفض صامت (بلا رسالة خطأ)
      "link"  → فيه رابط: رفض مع رسالة للزبون
    """
    if honeypot_triggered(form):
        return "bot"
    if contains_link(name) or contains_link(comment):
        return "link"
    return "ok"
