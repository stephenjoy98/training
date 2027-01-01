"""Draws the boxes that MedicRx's reading and the stamp reader are both measured on, so the two see exactly the same pictures.

    python3 stamps/boxes.py <medic-rx checkout> <out folder> test|dev|fresh|fresh2|busy

Writes <n>.jpg and boxes.json ({name: {lot, date, style}}). `test` was fixed before the reader was tuned and is only for the final
comparison; `dev` has other lots, other places and other letter shapes, and is for trying things. Neither is ever trained on.
`fresh` was made after `test` had been looked at: the same kinds of box with another seed and new lots, half of them with a Q or a 0 in it. No
emulator read it, so boxes.json has where "LOT" and "EXP" were drawn (`words`: left, top, right, bottom, angle, text) in place of ML Kit's boxes.
`fresh2` is another like it, made after `fresh` had been looked at. `busy` has made-up DINs, phone numbers and addresses around the stamp too.
The letter shapes "doto" and "pressed" use in `test` (Doto, Overpass Mono, Share Tech Mono) are in no training stamp.
"""
import json, math, os, random, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO, OUT, SET = sys.argv[1:4]
source = open(f"{REPO}/tools/smoke/make_boxes.py").read()
shapes = {}
exec(source[source.index("DOTS = {"):source.index("def stamp(")], shapes)  # MedicRx's own dot letters
DOTS, WIDE = shapes["DOTS"] | {"C": shapes["WIDE"]["C"]}, shapes["WIDE"]
SMOKE = {"stamped": ("497090", "2028-JA"), "askew": ("497090", "2028-JA"), "wide": ("497090", "2028-JA"), "october": ("K93095", "2027-0C"),
         "pressed": ("10527K", "2028-05"), "away": ("5263181940", "09/2027")}
NEW = SET not in ("test", "dev")
r = random.Random({"test": 20261231, "dev": 7, "fresh": 5150, "fresh2": 8086, "busy": 3141}[SET])
sans = lambda n: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", n)
def font(name, n, weight=None):
    f = ImageFont.truetype(f"{HERE}/fonts/{name}.ttf", n)
    if weight:
        axes = f.get_variation_axes()
        f.set_variation_by_axes([weight if a["maximum"] >= 700 else a["default"] for a in axes])
    return f

def lot(letters="AJSKC"):
    n = r.choice([6, 6, 6, 7, 8]); t = [r.choice("0123456789") for _ in range(n)]
    k = r.random()
    if k < .35: t[0] = r.choice(letters)
    elif k < .5: t[-1] = r.choice(letters)
    if NEW and r.random() < .5:   # a Q or a 0, wherever a letter may stand
        k = r.choice([0, 0, n - 1, n - 1, r.randrange(n)]); t[k] = r.choice("QQ0")
    return "".join(t)
def date(kinds=("two", "number")):
    y = r.randint(2027, 2031)
    if r.choice(kinds) == "two": return f"{y}-{r.choice(['JA', '0C'])}"
    return r.choice([f"{y}-{r.randint(1, 12):02d}", f"{r.randint(1, 12):02d}/{y}"])

def paper():
    c = r.randint(196, 240); return tuple(max(0, min(255, c + d)) for d in (r.randint(-4, 8), r.randint(-6, 4), r.randint(-24, 2)))
def words(d, x, y, step, size, pair=("LOT:", "EXP:")):
    for i, w in enumerate(pair): d.text((x, y + i * step), w, "#3A3A3A", sans(size)); drawn.append((d.textbbox((x, y + i * step), w, sans(size)), w))
    more(d, x, y, step, size)
def more(d, x, y, step, size):
    """Other print around a stamp, as on real boxes. Every number is made up."""
    if SET != "busy": return
    f = lambda n: "".join(r.choice("0123456789") for _ in range(n))
    above = [f"DIN {f(8)}", f"NPN {f(8)}", f"DIN: {f(8)}", f"REF {f(6)}", f"GTIN {f(14)}", f"80 TABLETS {f(5)}"]; phone = f"1-800-555-01{f(2)}"
    below = [phone, f"QUESTIONS? {phone}", f"{f(4)} MAIN STREET, UNIT {f(3)}", f"TORONTO ON M{f(1)}K {f(1)}B{f(1)}", f"TEL. 416-555-01{f(2)}", f"P.O. BOX {f(5)}"]
    for at, t in ((-step * r.uniform(.75, 1), r.choice(above)), (step * r.uniform(1.95, 2.2), r.choice(below))):
        n = int(size * r.uniform(.8, 1.05)); d.text((x, y + at), t, "#3A3A3A", sans(n)); drawn.append((d.textbbox((x, y + at), t, sans(n)), t))
drawn, placed = [], []   # where the words are: on the straight box, and in the picture
def finish(img, ground):
    lean = r.uniform(-4, 4); img = img.rotate(lean, Image.BICUBIC, fillcolor=ground)
    k = r.uniform(.72, 1.12); W, H = img.size
    small = img.resize((int(W * k), int(H * k)), Image.LANCZOS); out = Image.new("RGB", (W, H), ground)
    at = ((W - small.width) // 2 + r.randint(-30, 30), (H - small.height) // 2 + r.randint(-50, 50)); out.paste(small, at)
    c, s = math.cos(math.radians(lean)), math.sin(math.radians(lean)); placed[:] = []
    for (a, b, e, f), w in drawn:
        q = [((W / 2 + (x - W / 2) * c + (y - H / 2) * s) * k + at[0], (H / 2 - (x - W / 2) * s + (y - H / 2) * c) * k + at[1]) for x in (a, e) for y in (b, f)]
        placed.append([round(v, 1) for v in (min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q), -lean)] + [w])
    drawn.clear()
    if r.random() < .6:
        lo = r.randint(130, 215); g = Image.linear_gradient("L").rotate(r.choice([0, 90, 180, 270])).resize((W, H)).point(lambda v: lo + v * (255 - lo) // 255)
        out = ImageChops.multiply(out, Image.merge("RGB", [g] * 3))
    noise = Image.effect_noise((W, H), r.uniform(2, 9)); out = Image.blend(out, ImageChops.multiply(out, Image.merge("RGB", [noise.point(lambda v: min(255, v + 127))] * 3)), .6)
    return out.filter(ImageFilter.GaussianBlur(r.uniform(.3, 1.4)))

def dotted(table):
    """A stamp in MedicRx's dot letters, out of line with its words as on real boxes."""
    g = paper(); img = Image.new("RGB", (1080, 720), g); d = ImageDraw.Draw(img)
    a, b = lot(), date(("two", "two", "number")); size = r.randint(32, 44); step = r.randint(80, 108)
    words(d, 130, 240, step, size)
    sx, sy, dot = r.uniform(7.5, 10.5), r.uniform(5.6, 8.4), r.uniform(3, 4.8); x0 = r.randint(330, 420); y0 = 240 + r.randint(-8, 14); pitch = max(sy * r.uniform(7.9, 9.4), 46); gap = r.uniform(1.4, 2.2); sag = r.uniform(-.03, .03)
    ink = r.choice(["#1A1A1A", "#33282E", "#2B2E50"])
    for row, t in enumerate((a, b)):
        x = x0
        for ch in t:
            for j, line in enumerate(table[ch].split()):
                for i, on in enumerate(line):
                    if on == "1":
                        px = x + i * sx; py = y0 + row * pitch + j * sy + (px - x0) * sag
                        d.ellipse([px - dot, py - dot, px + dot, py + dot], fill=ink)
            x += (5 + gap - .4) * sx
    return finish(img, g), a, b
def printed(name, weight, lead, letters="ABCDEFGHJKLMNPRSTUVXYZ"):
    """Beside its words, in a font."""
    g = paper(); img = Image.new("RGB", (1080, 720), g); d = ImageDraw.Draw(img); a, b = lot(letters), date(("number", "two")); size = r.randint(34, 44); step = r.randint(76, 104)
    words(d, 130, 240, step, size); f = font(name, r.randint(50, 66), weight); x0 = r.randint(300, 400); y0 = 228 + r.randint(-6, 12); pitch = max(step * r.uniform(.8, 1), f.size * 1.02)
    for row, t in enumerate((a, b)):
        x = x0
        for ch in t: d.text((x, y0 + row * pitch), ch, "#1E1C1C", f); x += f.getlength(ch) + lead
    return finish(img, g), a, b
def pressed(name, weight):
    a, b = lot("ABCDEFGHJKLMNPRSTUVXYZ"), date(("number",)); m = Image.new("L", (1080, 720), 0); d = ImageDraw.Draw(m); f = font(name, r.randint(54, 66), weight); step = r.randint(82, 100)
    for row, t in enumerate((a, b)):
        x = 330
        for ch in t: d.text((x, 248 + row * step), ch, fill=r.randint(140, 255), font=f); x += f.getlength(ch) + r.uniform(16, 26)
    m = m.filter(ImageFilter.GaussianBlur(r.uniform(1.2, 1.9))); k = r.randint(1, 2); q = r.uniform(.17, .3); base = r.randint(160, 205)
    dark, lit = ImageChops.offset(m, k, -k).point(lambda v: int(v * q)), ImageChops.offset(m, -k, k).point(lambda v: int(v * q))
    img = Image.new("L", (1080, 720), base); img = ImageChops.subtract(ImageChops.add(img, lit), dark); d = ImageDraw.Draw(img)
    d.text((140, 260), "LOT", 40, sans(40)); d.text((140, 260 + step), "EXP", 40, sans(40)); drawn.extend((d.textbbox((140, 260 + i * step), w, sans(40)), w) for i, w in enumerate(("LOT", "EXP"))); more(d, 140, 260, step, 40)
    return finish(img.convert("RGB"), (base,) * 3), a, b
def again(name):
    img = Image.open(f"{REPO}/tools/smoke/{name}.png").convert("RGB"); return finish(img, img.getpixel((5, 5)))

os.makedirs(OUT, exist_ok=True); all_ = {}
def keep(style, img, a, b):
    n = f"{len(all_):03d}"; img.save(f"{OUT}/{n}.jpg", quality=90); all_[n] = dict(lot=a, date=b, style=style) | (dict(words=list(placed)) if NEW else {})
if SET == "test":
    for n, (a, b) in SMOKE.items():
        keep("as it is", Image.open(f"{REPO}/tools/smoke/{n}.png").convert("RGB"), a, b)
    for n, (a, b) in SMOKE.items():
        for _ in range(6): keep("moved", again(n), a, b)
    for _ in range(12): keep("dots", *dotted(DOTS))
    for _ in range(12): keep("wide dots", *dotted(DOTS | WIDE))
    for _ in range(16): keep("doto", *printed("Doto", r.choice([700, 900]), r.uniform(0, 8)))
    for i in range(12): keep("pressed", *pressed(("OverpassMono", "ShareTechMono-Regular")[i % 2], None if i % 2 else 400))
    for i in range(12): keep("print", *printed(("ShareTechMono-Regular", "OverpassMono")[i % 2], None if not i % 2 else 500, 0))
elif NEW:
    DOTS |= {"Q": "01110 10001 10001 10001 10101 10010 01101"}
    for _ in range(24): keep("dots", *dotted(DOTS))
    for _ in range(24): keep("wide dots", *dotted(DOTS | WIDE))
    for _ in range(16): keep("doto", *printed("Doto", r.choice([700, 900]), r.uniform(0, 8)))
    for i in range(24): keep("pressed", *pressed(("OverpassMono", "ShareTechMono-Regular")[i % 2], None if i % 2 else 400))
    for i in range(24): keep("print", *printed(("ShareTechMono-Regular", "OverpassMono")[i % 2], None if not i % 2 else 500, 0))
else:
    for n, (a, b) in SMOKE.items():
        for _ in range(4): keep("moved", again(n), a, b)
    for _ in range(14): keep("dots", *dotted(DOTS))
    for _ in range(14): keep("wide dots", *dotted(DOTS | WIDE))
    for _ in range(12): keep("pressed", *pressed("RobotoMono", 400))
    for _ in range(12): keep("print", *printed("VT323-Regular", None, 2))
json.dump(all_, open(f"{OUT}/boxes.json", "w"), indent=1)
print(len(all_), "boxes")
