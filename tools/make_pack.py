#!/usr/bin/env python3
"""One source tree -> four Minecraft Java resource packs."""
from __future__ import annotations
import json, math, random, shutil, struct, subprocess, wave, zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "pack_source"
DIST = ROOT / "dist"
VERSIONS = [("1.21.11", 774, 75, 0), ("26.1.2", 775, 84, 0), ("26.3", 777, 97, 1), ("26.4.1", 779, 104, 0)]
rng = random.Random(20261226)

def save_png(img, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG", optimize=True)

def noisy_fill(img, color, variation=8):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = color
            d = rng.randint(-variation, variation)
            px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)), a)

def make_gun_icon(path, kind):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if kind == "pistol":
        d.rectangle([14, 9, 29, 13], fill=(52, 56, 62, 255))
        d.rectangle([15, 9, 27, 10], fill=(92, 98, 106, 255))
        d.rectangle([27, 11, 30, 12], fill=(24, 26, 30, 255))
        d.rectangle([13, 12, 17, 14], fill=(40, 43, 48, 255))
        d.polygon([(13, 13), (18, 13), (16, 20), (14, 27), (9, 27), (11, 18)], fill=(119, 72, 36, 255))
        d.line([(11, 18), (15, 20)], fill=(73, 42, 20, 255), width=1)
        d.rectangle([15, 15, 19, 17], outline=(35, 37, 42, 255))
        d.point([(16, 16), (17, 16)], fill=(170, 174, 180, 255))
        d.line([(13, 9), (29, 9)], fill=(150, 155, 162, 255), width=1)
    elif kind == "rifle":
        d.rectangle([10, 10, 30, 12], fill=(45, 49, 55, 255))
        d.rectangle([11, 9, 28, 9], fill=(98, 104, 112, 255))
        d.rectangle([28, 10, 31, 12], fill=(22, 24, 28, 255))
        d.rectangle([2, 11, 10, 16], fill=(116, 68, 33, 255))
        d.rectangle([2, 11, 9, 12], fill=(151, 94, 48, 255))
        d.rectangle([10, 12, 18, 15], fill=(54, 58, 64, 255))
        d.rectangle([16, 13, 19, 21], fill=(37, 40, 45, 255))
        d.rectangle([19, 13, 21, 18], fill=(35, 37, 42, 255))
        d.rectangle([12, 16, 14, 20], fill=(34, 36, 41, 255))
        d.rectangle([24, 11, 26, 12], fill=(194, 49, 41, 255))
        d.line([(10, 10), (30, 10)], fill=(165, 170, 177, 255), width=1)
    else:
        d.rectangle([2, 21, 29, 27], fill=(36, 40, 42, 255))
        for x in range(4, 29, 4):
            d.rectangle([x, 22, x + 1, 26], fill=(94, 100, 101, 255))
        d.rectangle([4, 16, 28, 21], fill=(69, 91, 48, 255))
        d.rectangle([5, 16, 27, 17], fill=(100, 124, 69, 255))
        d.polygon([(6, 16), (9, 13), (25, 13), (27, 16)], fill=(80, 104, 56, 255))
        d.rectangle([12, 10, 21, 13], fill=(77, 100, 53, 255))
        d.rectangle([13, 9, 20, 10], fill=(105, 129, 73, 255))
        d.rectangle([21, 11, 31, 12], fill=(38, 42, 44, 255))
        d.rectangle([30, 10, 31, 13], fill=(25, 27, 29, 255))
        d.rectangle([16, 10, 17, 11], fill=(189, 52, 43, 255))
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a:
                n = rng.randint(-6, 6)
                px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)), a)
    save_png(img, path)

def make_material_texture(path, base, variation=10, pattern=None):
    img = Image.new("RGBA", (16, 16), base)
    noisy_fill(img, base, variation)
    if pattern == "track":
        d = ImageDraw.Draw(img)
        for x in range(0, 16, 4):
            d.rectangle([x, 0, x + 1, 15], fill=(32, 35, 37, 255))
        d.line([(0, 3), (15, 3)], fill=(94, 100, 101, 255))
        d.line([(0, 12), (15, 12)], fill=(94, 100, 101, 255))
    elif pattern == "metal":
        d = ImageDraw.Draw(img)
        for x in range(2, 16, 5):
            for y in range(2, 16, 5):
                d.point((x, y), fill=(152, 170, 120, 255))
    save_png(img, path)

def make_pack_icon(path):
    img = Image.new("RGBA", (128, 128), (18, 25, 31, 255))
    d = ImageDraw.Draw(img)
    for i in range(128):
        c = int(18 + i * 0.20)
        d.line([(0, i), (128, i)], fill=(c, min(255, c + 12), min(255, c + 16), 255))
    d.polygon([(0, 96), (128, 28), (128, 66), (0, 128)], fill=(180, 45, 35, 255))
    d.polygon([(0, 112), (128, 44), (128, 56), (0, 124)], fill=(226, 173, 66, 255))
    icon = Image.open(SRC / "assets/fuyao/textures/item/tank_item.png").convert("RGBA").resize((96, 96), Image.Resampling.NEAREST)
    img.alpha_composite(icon, (16, 16))
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
    except Exception:
        font = ImageFont.load_default()
    d.text((22, 94), "FUYAO", font=font, fill=(255, 244, 214, 255), stroke_width=2, stroke_fill=(32, 22, 14, 255))
    save_png(img, path)

def write_wave(path, samples, rate=44100):
    path.parent.mkdir(parents=True, exist_ok=True)
    wav = path.with_suffix(".wav")
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        data = bytearray()
        for s in samples:
            data += struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767))
        w.writeframes(data)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-c:a", "libvorbis", "-q:a", "4", str(path)], check=True)
    wav.unlink()

def make_sounds(sounds_dir):
    rate = 44100
    def env(i, n, attack=0.005, decay=5.0):
        t = i / rate
        return min(1.0, t / attack) * math.exp(-t * decay)
    n = int(rate * 0.30); s = []
    for i in range(n):
        t = i / rate
        s.append(0.52 * rng.uniform(-1, 1) * env(i, n, 0.002, 18.0) + 0.42 * math.sin(2 * math.pi * (150 - 180 * t) * t) * env(i, n, 0.002, 16.0) + 0.28 * math.sin(2 * math.pi * 1900 * t) * env(i, n, 0.001, 70.0))
    write_wave(sounds_dir / "pistol_fire.ogg", s)
    n = int(rate * 0.18); s = []
    for i in range(n):
        t = i / rate
        s.append(0.55 * rng.uniform(-1, 1) * env(i, n, 0.001, 32.0) + 0.30 * math.sin(2 * math.pi * (210 - 350 * t) * t) * env(i, n, 0.001, 28.0) + 0.32 * math.sin(2 * math.pi * 2600 * t) * env(i, n, 0.0005, 95.0))
    write_wave(sounds_dir / "rifle_fire.ogg", s)
    n = int(rate * 1.1); s = []
    for i in range(n):
        t = i / rate
        s.append(0.50 * rng.uniform(-1, 1) * env(i, n, 0.004, 4.0) + 0.62 * math.sin(2 * math.pi * (76 - 45 * t) * t) * env(i, n, 0.006, 3.0) + 0.20 * math.sin(2 * math.pi * 145 * t) * env(i, n, 0.004, 6.0))
    write_wave(sounds_dir / "cannon_fire.ogg", s)
    n = int(rate * 0.55); s = [0.0] * n
    for start, freq, amp in [(0.06, 1300, 0.65), (0.27, 950, 0.72), (0.40, 1700, 0.45)]:
        st = int(start * rate)
        for j in range(int(rate * 0.05)):
            if st + j >= n: break
            t = j / rate
            s[st + j] += amp * math.sin(2 * math.pi * freq * t) * math.exp(-t * 90) + amp * 0.35 * rng.uniform(-1, 1) * math.exp(-t * 110)
    write_wave(sounds_dir / "reload.ogg", s)
    n = int(rate * 2.0); s = []
    for i in range(n):
        t = i / rate
        f = 44 + 4 * math.sin(2 * math.pi * 1.5 * t)
        v = 0.5 * math.sin(2 * math.pi * f * t) + 0.25 * math.sin(2 * math.pi * f * 2 * t) + 0.10 * rng.uniform(-1, 1)
        fade = min(1.0, t / 0.08, (2.0 - t) / 0.12)
        s.append(0.55 * v * fade)
    write_wave(sounds_dir / "tank_engine.ogg", s)

def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def build_source():
    if SRC.exists(): shutil.rmtree(SRC)
    (SRC / "assets/fuyao/items").mkdir(parents=True)
    (SRC / "assets/fuyao/models/item").mkdir(parents=True)
    (SRC / "assets/fuyao/textures/item").mkdir(parents=True)
    (SRC / "assets/fuyao/sounds").mkdir(parents=True)
    make_gun_icon(SRC / "assets/fuyao/textures/item/pistol.png", "pistol")
    make_gun_icon(SRC / "assets/fuyao/textures/item/rifle.png", "rifle")
    make_gun_icon(SRC / "assets/fuyao/textures/item/tank_item.png", "tank")
    make_material_texture(SRC / "assets/fuyao/textures/item/tank_track.png", (48, 52, 54, 255), 8, "track")
    make_material_texture(SRC / "assets/fuyao/textures/item/tank_metal.png", (76, 101, 54, 255), 8, "metal")
    make_material_texture(SRC / "assets/fuyao/textures/item/tank_turret.png", (90, 116, 65, 255), 8, "metal")
    make_material_texture(SRC / "assets/fuyao/textures/item/tank_barrel.png", (45, 49, 52, 255), 6, None)
    make_pack_icon(SRC / "pack.png")
    make_sounds(SRC / "assets/fuyao/sounds")
    for item_id, model_id in [("pistol", "item/pistol"), ("rifle", "item/rifle"), ("tank_item", "item/tank_item"), ("tank_display", "item/tank_display")]:
        write_json(SRC / f"assets/fuyao/items/{item_id}.json", {"model": {"type": "minecraft:model", "model": f"fuyao:{model_id}"}})
    for name in ("pistol", "rifle", "tank_item"):
        write_json(SRC / f"assets/fuyao/models/item/{name}.json", {"parent": "minecraft:item/handheld", "textures": {"layer0": f"fuyao:item/{name}"}})
    tank = {
        "textures": {"track": "fuyao:item/tank_track", "metal": "fuyao:item/tank_metal", "turret": "fuyao:item/tank_turret", "barrel": "fuyao:item/tank_barrel", "red": "fuyao:item/tank_turret"},
        "elements": [
            {"from": [1, 0, 1], "to": [3, 4, 15], "faces": {f: {"texture": "#track", "uv": [0, 0, 16, 16]} for f in ("north", "south", "east", "west", "up", "down")}},
            {"from": [13, 0, 1], "to": [15, 4, 15], "faces": {f: {"texture": "#track", "uv": [0, 0, 16, 16]} for f in ("north", "south", "east", "west", "up", "down")}},
            {"from": [2.5, 3, 1.5], "to": [13.5, 7, 14], "faces": {f: {"texture": "#metal", "uv": [0, 0, 16, 16]} for f in ("north", "south", "east", "west", "up", "down")}},
            {"from": [5.5, 7, 5], "to": [10.5, 10, 11], "faces": {f: {"texture": "#turret", "uv": [0, 0, 16, 16]} for f in ("north", "south", "east", "west", "up", "down")}},
            {"from": [7, 8, 10.5], "to": [9, 9, 17], "faces": {f: {"texture": "#barrel", "uv": [0, 0, 16, 16]} for f in ("north", "south", "east", "west", "up", "down")}},
            {"from": [7, 10, 6.5], "to": [9, 10.8, 8.5], "faces": {f: {"texture": "#turret", "uv": [0, 0, 16, 16]} for f in ("north", "south", "east", "west", "up", "down")}}
        ],
        "display": {"gui": {"rotation": [30, 135, 0], "translation": [0, 0, 0], "scale": [0.72, 0.72, 0.72]}, "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]}, "fixed": {"rotation": [0, 180, 0], "translation": [0, 0, 0], "scale": [0.8, 0.8, 0.8]}}
    }
    write_json(SRC / "assets/fuyao/models/item/tank_display.json", tank)
    write_json(SRC / "assets/fuyao/sounds.json", {
        "pistol_fire": {"category": "player", "subtitle": "枪响", "sounds": [{"name": "fuyao:pistol_fire", "stream": False}]},
        "rifle_fire": {"category": "player", "subtitle": "步枪开火", "sounds": [{"name": "fuyao:rifle_fire", "stream": False}]},
        "cannon_fire": {"category": "hostile", "subtitle": "坦克开炮", "sounds": [{"name": "fuyao:cannon_fire", "stream": False}]},
        "reload": {"category": "player", "subtitle": "换弹", "sounds": [{"name": "fuyao:reload", "stream": False}]},
        "tank_engine": {"category": "neutral", "subtitle": "坦克引擎", "sounds": [{"name": "fuyao:tank_engine", "stream": False}]}
    })
    print("pack_source built:", SRC)

def build_zips():
    DIST.mkdir(parents=True, exist_ok=True)
    for old in DIST.glob("*.zip"): old.unlink()
    for label, protocol, major, minor in VERSIONS:
        stage = ROOT / "build_tmp" / label
        if stage.exists(): shutil.rmtree(stage)
        shutil.copytree(SRC, stage)
        write_json(stage / "pack.mcmeta", {"pack": {"description": "扶摇国战资源包 · 枪械/坦克模型与音效", "pack_format": major, "supported_formats": [major, major], "min_format": [major, minor], "max_format": [major, minor]}})
        out = DIST / f"fuyao-nationwar-{label}.zip"
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for p in sorted(stage.rglob("*")):
                if p.is_file(): z.write(p, p.relative_to(stage).as_posix())
        print(f"built {out.name}: {out.stat().st_size} bytes, pack_format={major}.{minor}, protocol={protocol}")
        shutil.rmtree(stage)
    tmp = ROOT / "build_tmp"
    if tmp.exists() and not any(tmp.iterdir()): tmp.rmdir()

if __name__ == "__main__":
    build_source()
    build_zips()
    print("done")
