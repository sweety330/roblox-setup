#!/usr/bin/env python3
"""نسخة اختيارية بمفتاح API — المفتاح يضعه المستخدم بنفسه في متغيرات البيئة.
من غير مفتاح: استخدم generate_map.py المحلي المجاني.

الإعداد (في Codespaces: Settings > Secrets، أو في الترمينال):
  export AI_API_KEY="..."        # مفتاحك انت، ما تحطوش في الكود ولا في الشات
  export AI_BASE_URL="https://api.openai.com/v1"   # أي مزود متوافق مع OpenAI
  export AI_MODEL="gpt-4o-mini"

Usage: python3 ai_generate.py --prompt "مدينة ليلية فيها برج ساعة" --name NightCity
       python3 ai_generate.py --dry-run   # يفحص الإعداد من غير ما يبعت حاجة
"""
import argparse, json, os, sys, urllib.request
from pathlib import Path
from generate_map import Part, rbxlx, rojo_project

SYSTEM = ("You generate Roblox map parts. Reply with ONLY a JSON array of parts: "
          '[{"name":"...","size":[x,y,z],"pos":[x,y,z],"color":[r,g,b],'
          '"material":"SmoothPlastic","shape":"Block"}]. '
          "Include a ground part and one SpawnLocation part with class_name SpawnLocation. "
          "Max 300 parts. Sizes/positions in studs, ground top at y=0.")

def validate(raw):
    data = json.loads(raw)
    if not isinstance(data, list) or not data:
        raise ValueError("الرد مش قائمة أجزاء")
    parts = []
    for d in data[:300]:
        size = [max(0.2, min(512, float(v))) for v in d["size"]]
        pos = [max(-1000, min(1000, float(v))) for v in d["pos"]]
        color = tuple(max(0, min(255, int(v))) for v in d.get("color", [180, 180, 180]))
        parts.append(Part(str(d.get("name", "Part"))[:60], tuple(size), tuple(pos), color,
                          str(d.get("material", "SmoothPlastic")),
                          str(d.get("shape", "Block")),
                          "SpawnLocation" if d.get("class_name") == "SpawnLocation" else "Part"))
    if not any(p.class_name == "SpawnLocation" for p in parts):
        parts.append(Part("Spawn", (10, 1, 10), (0, 1, 0), (120, 200, 120),
                          class_name="SpawnLocation"))
    return parts

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", default="مدينة صغيرة")
    ap.add_argument("--name", default="AiMap")
    ap.add_argument("--out", default="output")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    key = os.environ.get("AI_API_KEY", "")
    base = os.environ.get("AI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("AI_MODEL", "gpt-4o-mini")
    if a.dry_run:
        print(f"base={base} model={model} key={'موجود' if key else 'مش موجود — حط AI_API_KEY بنفسك'}")
        return 0 if key else 2
    if not key:
        print("مفيش AI_API_KEY. حط مفتاحك بنفسك في Secrets، أو استخدم generate_map.py المجاني.")
        return 2
    body = json.dumps({"model": model, "messages": [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": a.prompt}]}).encode()
    req = urllib.request.Request(base + "/chat/completions", data=body, headers={
        "Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        reply = json.loads(r.read())["choices"][0]["message"]["content"]
    reply = reply.strip().removeprefix("```json").removeprefix("```").removesuffix("```")
    parts = validate(reply)
    out = Path(a.out) / a.name
    out.mkdir(parents=True, exist_ok=True)
    place = out / f"{a.name}.rbxlx"
    place.write_text(rbxlx(parts, a.name), encoding="utf-8")
    rojo_project(out, a.name, "ai", 0, 0)
    print(f"OK ai -> {place} ({len(parts)} parts)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
