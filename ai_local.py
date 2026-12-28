#!/usr/bin/env python3
"""AI محلي خفيف بالوصف — من غير API ومن غير نت.
بيفهم كلمات عربي وإنجليزي ويحوّلها لقالب وإعدادات، ويولّد ملفات الماب.

Usage: python3 ai_local.py "جزيرة كبيرة فيها نخل وكوخ بالليل" --name MyIsland
"""
import argparse, hashlib, re, sys
from pathlib import Path
from generate_map import generate

KEYWORDS = {
    "city": ["مدينة", "مدينه", "شارع", "شوارع", "مباني", "عمارات", "city", "street", "buildings"],
    "race": ["سباق", "عربيات", "سيارات", "حلبة", "race", "racing", "track", "cars"],
    "base": ["قاعدة", "قاعده", "حصن", "معسكر", "جيش", "base", "fort", "military"],
    "island": ["جزيرة", "جزيزة", "بحر", "شاطئ", "نخل", "island", "beach", "sea", "palm"],
}

def parse_description(text):
    t = text.lower()
    scores = {tpl: sum(t.count(k) for k in words) for tpl, words in KEYWORDS.items()}
    template = max(scores, key=scores.get) if max(scores.values()) > 0 else "city"
    size = 140
    if any(w in t for w in ["كبير", "كبيرة", "ضخم", "واسع", "big", "huge", "large"]):
        size = 220
    if any(w in t for w in ["صغير", "صغيرة", "small", "tiny"]):
        size = 90
    night = any(w in t for w in ["ليل", "ليلي", "بالليل", "night", "dark", "مظلم"])
    sunset = any(w in t for w in ["غروب", "sunset"])
    seed = int(hashlib.md5(text.encode()).hexdigest()[:6], 16) % 100000
    return {"template": template, "size": size, "seed": seed,
            "clock": 0.0 if night else (17.8 if sunset else 14.5),
            "night": night, "sunset": sunset}

def generate_from_description(text, name="MyMap", out_root=Path("output")):
    info = parse_description(text)
    out, place, count = generate(info["template"], name, info["seed"], info["size"], out_root)
    if info["clock"] != 14.5:  # ظبط وقت الإضاءة في ملف الماب
        xml = place.read_text(encoding="utf-8")
        xml = xml.replace('<float name="ClockTime">14.5</float>',
                          f'<float name="ClockTime">{info["clock"]}</float>')
        place.write_text(xml, encoding="utf-8")
    info.update({"name": name, "parts": count, "place": str(place), "out": str(out)})
    return info

def main(argv=None):
    ap = argparse.ArgumentParser(description="ولّد ماب روبلوكس من وصف نصي — محلي ومجاني")
    ap.add_argument("description", help="وصف الماب بالعربي أو الإنجليزي")
    ap.add_argument("--name", default="MyMap")
    ap.add_argument("--out", default="output")
    a = ap.parse_args(argv)
    name = re.sub(r"[^A-Za-z0-9_-]", "", a.name) or "MyMap"
    info = generate_from_description(a.description, name, Path(a.out))
    print(f"فهمت: قالب={info['template']} مقاس={info['size']} بذرة={info['seed']} "
          f"{'ليل' if info['night'] else 'غروب' if info['sunset'] else 'نهار'}")
    print(f"OK -> {info['place']} ({info['parts']} parts)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
