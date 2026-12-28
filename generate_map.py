#!/usr/bin/env python3
"""مولّد مابات روبلوكس محلي خفيف — من غير أي API.
يولّد: ملف .rbxlx يفتح في Ro-Studio على التليفون + مشروع Rojo كامل.
Usage: python3 generate_map.py --template city --name MyCity --seed 7
"""
import argparse, json, math, random, sys
from pathlib import Path
from xml.sax.saxutils import escape

TEMPLATES = ("city", "race", "base", "island")

class Part:
    def __init__(self, name, size, pos, color, material="SmoothPlastic", shape="Block", class_name="Part"):
        self.name, self.size, self.pos, self.color = name, size, pos, color
        self.material, self.shape, self.class_name = material, shape, class_name

def city(rng, s):
    p = [Part("Ground", (s, 2, s), (0, -1, 0), (90, 160, 90), "Grass")]
    p.append(Part("RoadX", (s, 0.4, 14), (0, 0.2, 0), (45, 45, 50), "Asphalt"))
    p.append(Part("RoadZ", (14, 0.4, s), (0, 0.21, 0), (45, 45, 50), "Asphalt"))
    for i in range(-int(s//2)+10, int(s//2), 12):
        p.append(Part("LineX", (5, 0.45, 0.6), (i, 0.25, 0), (240, 220, 90)))
        p.append(Part("LineZ", (0.6, 0.45, 5), (0, 0.26, i), (240, 220, 90)))
    colors = [(200,120,90),(120,150,200),(210,190,140),(160,160,175),(190,140,170)]
    n = 0
    for x in range(-int(s//2)+18, int(s//2)-10, 26):
        for z in range(-int(s//2)+18, int(s//2)-10, 26):
            if abs(x) < 16 or abs(z) < 16:
                continue
            h = rng.choice([14, 20, 28, 38, 50]); n += 1
            c = rng.choice(colors)
            p.append(Part(f"Building{n}", (16, h, 16), (x, h/2, z), c, "Concrete"))
            p.append(Part(f"Roof{n}", (17, 1.5, 17), (x, h+0.75, z), (70, 70, 80), "Concrete"))
            for wy in range(4, h-2, 6):
                p.append(Part(f"Window{n}_{wy}", (12, 2.4, 0.3), (x, wy, z-8.1), (170, 220, 255), "Glass"))
    for i in range(-int(s//2)+14, int(s//2), 28):
        for side in (-9, 9):
            p.append(Part("LampPole", (0.5, 9, 0.5), (i, 4.5, side), (60, 60, 65), "Metal"))
            p.append(Part("LampHead", (1.6, 0.6, 1.6), (i, 9.2, side), (255, 240, 180), "Neon"))
    p.append(Part("Spawn", (10, 1, 10), (0, 0.7, 22), (120, 200, 120), class_name="SpawnLocation"))
    return p

def race(rng, s):
    p = [Part("Ground", (s+60, 2, s+60), (0, -1.2, 0), (80, 150, 85), "Grass")]
    w, t = s/2, 18  # half extent, track width
    # rectangular loop: 4 straights
    p.append(Part("TrackN", (s+t, 0.6, t), (0, 0.3, -w), (50, 50, 55), "Asphalt"))
    p.append(Part("TrackS", (s+t, 0.6, t), (0, 0.3, w), (50, 50, 55), "Asphalt"))
    p.append(Part("TrackE", (t, 0.6, s-t), (w, 0.3, 0), (50, 50, 55), "Asphalt"))
    p.append(Part("TrackW", (t, 0.6, s-t), (-w, 0.3, 0), (50, 50, 55), "Asphalt"))
    for i in range(8):  # start line checkers
        for j in range(2):
            c = (240, 240, 240) if (i+j) % 2 == 0 else (20, 20, 20)
            p.append(Part("StartLine", (2.2, 0.7, 2.2), (-w+2+j*2.4, 0.65, -w-7+i*2), c))
    # barriers red/white around outside
    k = 0
    for i in range(-int(w)-6, int(w)+8, 8):
        for z in (-w-11, w+11):
            k += 1
            p.append(Part("Barrier", (7, 2, 1.2), (i, 1.4, z), (220, 60, 60) if k % 2 else (240, 240, 240)))
        for x in (-w-11, w+11):
            k += 1
            p.append(Part("Barrier", (1.2, 2, 7), (x, 1.4, i), (220, 60, 60) if k % 2 else (240, 240, 240)))
    for i, (x, z) in enumerate([(0, -w), (w, 0), (0, w), (-w, 0)]):
        p.append(Part(f"Checkpoint{i+1}", (10, 8, 1), (x, 4.6, z), (255, 200, 60), "Neon"))
    for i in range(14):  # trees inside/outside
        x, z = rng.uniform(-w+22, w-22), rng.uniform(-w+22, w-22)
        p.append(Part("Trunk", (1.4, 7, 1.4), (x, 3.5, z), (110, 75, 45), "Wood"))
        p.append(Part("Leaves", (7, 7, 7), (x, 10, z), (60, 150, 70), shape="Ball"))
    p.append(Part("Spawn", (10, 1, 10), (-w, 1.1, -w+16), (120, 200, 120), class_name="SpawnLocation"))
    return p

def base(rng, s):
    p = [Part("Ground", (s+40, 2, s+40), (0, -1, 0), (150, 145, 130), "Concrete")]
    p.append(Part("Floor", (s, 1, s), (0, 0.5, 0), (110, 115, 125), "Concrete"))
    h, w = 14, s/2
    p.append(Part("WallN", (s, h, 2), (0, h/2+1, -w), (140, 120, 100), "Brick"))
    p.append(Part("WallE", (2, h, s), (w, h/2+1, 0), (140, 120, 100), "Brick"))
    p.append(Part("WallW", (2, h, s), (-w, h/2+1, 0), (140, 120, 100), "Brick"))
    seg = (s-14)/2  # south wall with door gap
    p.append(Part("WallS1", (seg, h, 2), (-(7+seg/2), h/2+1, w), (140, 120, 100), "Brick"))
    p.append(Part("WallS2", (seg, h, 2), (7+seg/2, h/2+1, w), (140, 120, 100), "Brick"))
    p.append(Part("DoorTop", (14, 4, 2), (0, h-1, w), (140, 120, 100), "Brick"))
    for x in (-w, w):
        for z in (-w, w):
            p.append(Part("Tower", (10, 24, 10), (x, 12, z), (125, 105, 90), "Brick"))
            p.append(Part("TowerTop", (12, 2, 12), (x, 25, z), (90, 70, 60), "Wood"))
    p.append(Part("HQ", (26, 12, 18), (0, 7, -w+16), (170, 175, 185), "Concrete"))
    p.append(Part("HQRoof", (28, 2, 20), (0, 14, -w+16), (200, 80, 70), "SmoothPlastic"))
    for i in range(12):
        x, z = rng.uniform(-w+10, w-10), rng.uniform(-w+30, w-10)
        p.append(Part("Crate", (4, 4, 4), (x, 3, z), (165, 125, 80), "Wood"))
    for i, x in enumerate(range(-int(w)+12, int(w), 24)):
        p.append(Part("LampPole", (0.5, 10, 0.5), (x, 6, w-8), (60, 60, 65), "Metal"))
        p.append(Part("LampHead", (1.8, 0.7, 1.8), (x, 11.2, w-8), (255, 240, 180), "Neon"))
    p.append(Part("Spawn", (10, 1, 10), (0, 1.6, 0), (120, 200, 120), class_name="SpawnLocation"))
    return p

def island(rng, s):
    p = [Part("Water", (s*2.4, 2, s*2.4), (0, -2.2, 0), (50, 140, 210), "SmoothPlastic")]
    p.append(Part("Sand", (s, 4, s), (0, 0, 0), (235, 215, 160), "Sand", shape="Cylinder"))
    p.append(Part("GrassTop", (s*0.72, 3, s*0.72), (0, 2.2, 0), (95, 175, 95), "Grass", shape="Cylinder"))
    for i in range(16):
        a = rng.uniform(0, math.tau); r = rng.uniform(s*0.18, s*0.4)
        x, z = math.cos(a)*r, math.sin(a)*r
        p.append(Part("PalmTrunk", (1.3, 11, 1.3), (x, 8, z), (140, 105, 70), "Wood"))
        for j in range(5):
            ang = j * math.tau / 5
            p.append(Part("PalmLeaf", (8, 0.5, 2.2),
                          (x+math.cos(ang)*3.4, 14, z+math.sin(ang)*3.4), (55, 160, 80)))
    for i in range(10):
        a = rng.uniform(0, math.tau); r = rng.uniform(s*0.3, s*0.47)
        sz = rng.uniform(3, 7)
        p.append(Part("Rock", (sz, sz*0.8, sz), (math.cos(a)*r, 2.5, math.sin(a)*r),
                      (140, 140, 145), "Rock", shape="Ball"))
    p.append(Part("Hut", (16, 9, 14), (0, 8, -14), (190, 155, 110), "Wood"))
    p.append(Part("HutRoof", (19, 2, 17), (0, 13.5, -14), (160, 95, 60), "Wood"))
    p.append(Part("Dock", (8, 1, 34), (0, 1.6, s*0.55), (150, 115, 80), "WoodPlanks"))
    p.append(Part("Spawn", (10, 1, 10), (0, 4.4, 10), (120, 200, 120), class_name="SpawnLocation"))
    return p

BUILDERS = {"city": city, "race": race, "base": base, "island": island}
MATERIALS = {"Plastic":256,"SmoothPlastic":272,"Neon":288,"Wood":512,"WoodPlanks":528,
             "Marble":784,"Concrete":816,"Brick":848,"Rock":896,"Sand":1296,"Grass":1280,
             "Metal":1088,"Glass":1568,"Asphalt":800}
SHAPES = {"Block":1, "Ball":0, "Cylinder":2}

def rbxlx(parts, name):
    items = []
    for i, pt in enumerate(parts):
        r, g, b = [c/255 for c in pt.color]
        x, y, z = pt.pos; sx, sy, sz = pt.size
        rot = ""
        if pt.shape == "Cylinder":  # cylinder axis is X in Roblox; rotate to stand up
            rot = "<R00>0</R00><R01>0</R01><R02>1</R02><R10>0</R10><R11>1</R11><R12>0</R12><R20>-1</R20><R21>0</R21><R22>0</R22>"
        else:
            rot = "<R00>1</R00><R01>0</R01><R02>0</R02><R10>0</R10><R11>1</R11><R12>0</R12><R20>0</R20><R21>0</R21><R22>1</R22>"
        items.append(f'''<Item class="{pt.class_name}" referent="RBX{i}">
<Properties>
<string name="Name">{escape(pt.name)}</string>
<bool name="Anchored">true</bool>
<token name="Material">{MATERIALS.get(pt.material,272)}</token>
<token name="shape">{SHAPES.get(pt.shape,1)}</token>
<Color3 name="Color"><R>{r:.4f}</R><G>{g:.4f}</G><B>{b:.4f}</B></Color3>
<Vector3 name="size"><X>{sx}</X><Y>{sy}</Y><Z>{sz}</Z></Vector3>
<CoordinateFrame name="CFrame"><X>{x:.2f}</X><Y>{y:.2f}</Y><Z>{z:.2f}</Z>{rot}</CoordinateFrame>
</Properties>
</Item>''')
    return f'''<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://www.roblox.com/roblox.xsd" version="4">
<External>null</External>
<External>nil</External>
<Item class="Workspace" referent="RBXW">
<Properties><string name="Name">Workspace</string></Properties>
<Item class="Folder" referent="RBXF">
<Properties><string name="Name">{escape(name)}</string></Properties>
{chr(10).join(items)}
</Item>
</Item>
<Item class="Lighting" referent="RBXL">
<Properties><string name="Name">Lighting</string><float name="ClockTime">14.5</float><float name="Brightness">2</float></Properties>
</Item>
</roblox>
'''

def rojo_project(out: Path, name, template, seed, size):
    (out / "src" / "ServerScriptService").mkdir(parents=True, exist_ok=True)
    (out / "src" / "ReplicatedStorage").mkdir(parents=True, exist_ok=True)
    project = {"name": name, "tree": {"$className": "DataModel",
        "ServerScriptService": {"$path": "src/ServerScriptService"},
        "ReplicatedStorage": {"$path": "src/ReplicatedStorage"},
        "Workspace": {"$className": "Workspace", "$properties": {"Gravity": 196.2}},
        "Lighting": {"$className": "Lighting", "$properties": {"ClockTime": 14.5, "Brightness": 2}}}}
    (out / "default.project.json").write_text(json.dumps(project, indent=2), encoding="utf-8")
    (out / "src" / "ReplicatedStorage" / "MapConfig.luau").write_text(
        f"-- إعدادات الماب\nreturn {{\n\tTemplate = \"{template}\",\n\tSeed = {seed},\n\tSize = {size},\n}}\n",
        encoding="utf-8")
    (out / "src" / "ServerScriptService" / "MapBuilder.server.luau").write_text(
        "-- الماب نفسه موجود جاهز في ملف .rbxlx — افتحه في Ro-Studio على التليفون.\n"
        "-- السكربت ده بس بيأكد إن الماب اتحمّل.\n"
        "local config = require(game.ReplicatedStorage:WaitForChild(\"MapConfig\"))\n"
        "print(\"Map loaded:\", config.Template, \"seed\", config.Seed)\n", encoding="utf-8")

def generate(template, name, seed=7, size=140, out_root=Path("output")):
    if template not in BUILDERS:
        raise ValueError(f"template must be one of {TEMPLATES}")
    rng = random.Random(seed)
    parts = BUILDERS[template](rng, size)
    out = out_root / name
    out.mkdir(parents=True, exist_ok=True)
    place = out / f"{name}.rbxlx"
    place.write_text(rbxlx(parts, name), encoding="utf-8")
    rojo_project(out, name, template, seed, size)
    (out / "README.md").write_text(
        f"# {name}\n\nقالب: {template} — بذرة: {seed} — أجزاء: {len(parts)}\n\n"
        f"افتح `{name}.rbxlx` في Ro-Studio على التليفون، أو ابنِ مشروع Rojo بـ `rojo build -o {name}.rbxl`.\n",
        encoding="utf-8")
    return out, place, len(parts)

def main(argv=None):
    ap = argparse.ArgumentParser(description="مولّد مابات روبلوكس محلي من غير API")
    ap.add_argument("--template", choices=TEMPLATES, default="city")
    ap.add_argument("--name", default="MyMap")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--size", type=int, default=140)
    ap.add_argument("--out", default="output")
    a = ap.parse_args(argv)
    out, place, count = generate(a.template, a.name, a.seed, a.size, Path(a.out))
    print(f"OK {a.template} -> {place} ({count} parts, {place.stat().st_size} bytes)")
    print(f"Rojo project: {out}/default.project.json")
    return 0

if __name__ == "__main__":
    sys.exit(main())
