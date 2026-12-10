#!/usr/bin/env python3
"""تجهيز كابشن وهاشتاجات للفيديوهات حسب البراند والمنصة.

أمثلة:
  python3 captions.py --brand fekra --title "٥ مدن اختفت من الخريطة" --point "كل مدينة اختفت لسبب مختلف" --point "أشهرها في أمريكا الجنوبية"
  python3 captions.py --brand reelsawy --title "البواب - الورد" --platform youtube
  python3 captions.py --brand masrtoday --title "قرار جديد من الحكومة" --platform tiktok --short
"""

import argparse
import sys

BRANDS = {
    "fekra": {
        "name": "فكرة",
        "hashtags": ["#فكرة", "#معلومات", "#حقائق", "#مصر"],
        "tags_by_topic": {
            "وصفات": ["#طبخ", "#وصفات", "#اكل_بيتي"],
            "أفلام": ["#أفلام", "#سينما"],
            "جرائم": ["#جرائم", "#قصص_حقيقية"],
            "مدن": ["#مدن", "#جغرافيا"],
            "اختراعات": ["#اختراعات", "#علوم"],
            "صحة": ["#صحة", "#معلومات_طبية"],
        },
        "cta": "متابعة الصفحة عشان يوصلك كل جديد.",
    },
    "reelsawy": {
        "name": "ريلزاوي",
        "hashtags": ["#ريلزاوي", "#دراما", "#تلخيص_افلام"],
        "tags_by_topic": {},
        "cta": "لو عجبك، تابعنا عشان الحلقة الجاية.",
    },
    "masrtoday": {
        "name": "مصر اليوم",
        "hashtags": ["#مصر_اليوم", "#أخبار", "#مصر"],
        "tags_by_topic": {},
        "cta": "تابعنا عشان تعرف الخبر الأول.",
    },
}

PLATFORM_HASHTAG_LIMIT = {
    "facebook": 5,
    "instagram": 10,
    "tiktok": 6,
    "youtube": 3,
}


def build_caption(brand_key, title, points, platform, short):
    brand = BRANDS[brand_key]
    lines = [title.strip()]

    if points and not short:
        lines.append("")
        for i, point in enumerate(points, 1):
            lines.append(f"{i}. {point.strip()}")

    if not short:
        lines.append("")
        lines.append(brand["cta"])

    tags = list(brand["hashtags"])
    for point in points or []:
        for topic, topic_tags in brand["tags_by_topic"].items():
            if topic in point and topic_tags:
                tags.extend(topic_tags)
                break

    seen, unique = set(), []
    for tag in tags:
        if tag not in seen:
            seen.add(tag)
            unique.append(tag)

    limit = PLATFORM_HASHTAG_LIMIT.get(platform, 6)
    unique = unique[:limit]

    lines.append("")
    lines.append(" ".join(unique))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="كابشن جاهز للنسخ لكل براند ومنصة")
    parser.add_argument("--brand", required=True, choices=sorted(BRANDS), help="fekra | reelsawy | masrtoday")
    parser.add_argument("--title", required=True, help="عنوان الفيديو أو الهوك")
    parser.add_argument("--point", action="append", default=[], help="نقطة من محتوى الفيديو (تتكرر)")
    parser.add_argument("--platform", default="instagram", choices=sorted(PLATFORM_HASHTAG_LIMIT))
    parser.add_argument("--short", action="store_true", help="كابشن قصير من غير نقاط")
    args = parser.parse_args()

    caption = build_caption(args.brand, args.title, args.point, args.platform, args.short)
    print(caption)
    print()
    print(f"[{BRANDS[args.brand]['name']} · {args.platform} · {len(caption)} حرف]", file=sys.stderr)


if __name__ == "__main__":
    main()
