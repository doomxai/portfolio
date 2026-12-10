#!/usr/bin/env python3
"""فحص الفيديو قبل النشر: المقاس، المدة، الصوت، ومعدل الإطارات.

بيستخدم ffprobe (بييجي مع ffmpeg).

أمثلة:
  python3 reel_check.py final.mp4
  python3 reel_check.py clips/*.mp4
  python3 reel_check.py --strict final.mp4
"""

import argparse
import json
import shutil
import subprocess
import sys

TARGET_RATIO = 9 / 16
RATIO_TOLERANCE = 0.02
MIN_SECONDS = 3
MAX_SECONDS = 90


def ffprobe_path():
    for candidate in ("ffprobe", "/opt/instinct/media/bin/ffprobe"):
        found = shutil.which(candidate) or (candidate if shutil.which(candidate) else None)
        if found:
            return found
    return None


def probe(path, ffprobe):
    cmd = [
        ffprobe, "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "ffprobe failed")
    return json.loads(result.stdout)


def check(path, ffprobe, strict):
    data = probe(path, ffprobe)
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duration = float(data.get("format", {}).get("duration", 0) or 0)

    problems, notes = [], []

    if video is None:
        problems.append("مفيش مسار فيديو")
        width = height = fps = 0
    else:
        width = int(video.get("width", 0))
        height = int(video.get("height", 0))
        fps = video.get("r_frame_rate", "0/1")
        try:
            num, den = fps.split("/")
            fps_value = float(num) / float(den or 1)
        except (ValueError, ZeroDivisionError):
            fps_value = 0.0

        ratio = (width / height) if height else 0
        if abs(ratio - TARGET_RATIO) > RATIO_TOLERANCE:
            problems.append(f"المقاس مش ٩:١٦ ({width}×{height})")
        if max(width, height) < 1080:
            notes.append(f"الدقة أقل من 1080 ({width}×{height})")
        if fps_value and fps_value < 24:
            notes.append(f"معدل الإطارات واطي ({fps_value:.0f})")

    if duration < MIN_SECONDS:
        problems.append(f"المدة قصيرة ({duration:.1f} ثانية)")
    if duration > MAX_SECONDS:
        problems.append(f"المدة طويلة ({duration:.1f} ثانية)")

    if audio is None:
        notes.append("مفيش صوت")

    ok = not problems
    label = "تمام" if ok else "فيه مشكلة"
    print(f"\n{path}")
    print(f"  المدة: {duration:.1f} ثانية | المقاس: {width}×{height} | الإطارات: {fps}")
    print(f"  الصوت: {'موجود' if audio else 'مش موجود'} | النتيجة: {label}")
    for problem in problems:
        print(f"  ✗ {problem}")
    for note in notes:
        print(f"  ! {note}")

    if strict and notes:
        return False
    return ok


def main():
    parser = argparse.ArgumentParser(description="فحص فيديوهات الريلز قبل النشر")
    parser.add_argument("files", nargs="+", help="مسارات ملفات الفيديو")
    parser.add_argument("--strict", action="store_true", help="اعتبر أي ملاحظة (دقة، صوت، إطارات) فشل")
    args = parser.parse_args()

    ffprobe = ffprobe_path()
    if not ffprobe:
        print("مش لاقي ffprobe. ثبّت ffmpeg الأول.", file=sys.stderr)
        return 2

    all_ok = True
    for path in args.files:
        try:
            all_ok = check(path, ffprobe, args.strict) and all_ok
        except Exception as exc:  # noqa: BLE001
            print(f"\n{path}\n  ✗ مقدرتش أقرا الملف: {exc}")
            all_ok = False

    print()
    print("النتيجة النهائية:", "كله تمام" if all_ok else "فيه ملفات محتاجة تعديل")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
