#!/usr/bin/env python3
"""سجل بسيط لكل فيديو نزل: البراند، المنصة، العنوان، اللينك، والتاريخ.

بيخزّن في ملف CSV واحد تقدر تفتحه في إكسل أو جوجل شيتس.

أمثلة:
  python3 publish_log.py add --brand fekra --platform tiktok --title "٥ مدن اختفت" --url https://...
  python3 publish_log.py list
  python3 publish_log.py list --brand reelsawy --days 7
  python3 publish_log.py stats
"""

import argparse
import csv
import os
from collections import Counter
from datetime import date, datetime, timedelta

DEFAULT_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "publish_log.csv")
FIELDS = ["date", "brand", "platform", "title", "url"]


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def save(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def cmd_add(args):
    rows = load(args.log)
    rows.append({
        "date": args.date or date.today().isoformat(),
        "brand": args.brand,
        "platform": args.platform,
        "title": args.title,
        "url": args.url or "",
    })
    save(args.log, rows)
    print(f"اتسجل: {args.brand} / {args.platform} / {args.title}  (إجمالي {len(rows)} فيديو)")


def cmd_list(args):
    rows = load(args.log)
    if args.brand:
        rows = [r for r in rows if r["brand"] == args.brand]
    if args.platform:
        rows = [r for r in rows if r["platform"] == args.platform]
    if args.days:
        cutoff = date.today() - timedelta(days=args.days)
        rows = [r for r in rows if r["date"] and date.fromisoformat(r["date"]) >= cutoff]

    if not rows:
        print("السجل فاضي.")
        return
    for row in rows:
        print(f"{row['date']}  {row['brand']:<10} {row['platform']:<10} {row['title']}")
    print(f"\nالإجمالي: {len(rows)} فيديو")


def cmd_stats(args):
    rows = load(args.log)
    if not rows:
        print("السجل فاضي.")
        return
    by_brand = Counter(r["brand"] for r in rows)
    by_platform = Counter(r["platform"] for r in rows)
    week = date.today() - timedelta(days=7)
    last_week = sum(1 for r in rows if r["date"] and date.fromisoformat(r["date"]) >= week)

    print("حسب البراند:")
    for brand, count in by_brand.most_common():
        print(f"  {brand}: {count}")
    print("\nحسب المنصة:")
    for platform, count in by_platform.most_common():
        print(f"  {platform}: {count}")
    print(f"\nآخر ٧ أيام: {last_week} فيديو")
    print(f"إجمالي: {len(rows)} فيديو")


def main():
    parser = argparse.ArgumentParser(description="سجل نشر الفيديوهات")
    parser.add_argument("--log", default=DEFAULT_LOG, help="مسار ملف CSV")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="سجّل فيديو نزل")
    add.add_argument("--brand", required=True)
    add.add_argument("--platform", required=True)
    add.add_argument("--title", required=True)
    add.add_argument("--url", default="")
    add.add_argument("--date", default="")
    add.set_defaults(func=cmd_add)

    listing = sub.add_parser("list", help="اعرض السجل")
    listing.add_argument("--brand")
    listing.add_argument("--platform")
    listing.add_argument("--days", type=int)
    listing.set_defaults(func=cmd_list)

    stats = sub.add_parser("stats", help="إحصائيات سريعة")
    stats.set_defaults(func=cmd_stats)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
