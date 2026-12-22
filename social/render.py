"""Hewn daily post cards (1080x1350, cream). One function per post type.
Text passed in is used word for word; it is only wrapped and sized, never changed."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
W, H = 1080, 1350
BG = (240, 235, 226); INK = (28, 28, 30); MUTE = (107, 101, 94); COP = (184, 115, 51); LINE = (221, 213, 201)
X = 96; MW = W - 2 * X; FOOT_Y = H - 96 - 72


def lora(size, weight="Bold", italic=False):
    f = ImageFont.truetype(os.path.join(A, "Lora-Italic-Variable.ttf" if italic else "Lora-Variable.ttf"), size)
    f.set_variation_by_name(weight + (" Italic" if italic else "") if not (italic and weight == "Regular") else "Italic")
    return f


def inter(size, weight="Medium"):
    return ImageFont.truetype(os.path.join(A, f"Inter-{weight}.otf"), size)


_icon = Image.open(os.path.join(A, "hewn-icon-512.png")).convert("RGB").resize((72, 72), Image.LANCZOS)
_icm = Image.new("L", (72, 72), 0); ImageDraw.Draw(_icm).rounded_rectangle([0, 0, 71, 71], radius=16, fill=255)


def wrap(d, text, font, maxw):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=font) <= maxw: cur = t
            else: lines.append(cur); cur = w
        lines.append(cur)
    if len(lines) > 1 and len(lines[-1].split()) == 1 and len(lines[-2].split()) > 2:
        prev = lines[-2].split(); lines[-2] = " ".join(prev[:-1]); lines[-1] = prev[-1] + " " + lines[-1]
    return lines


def fit(d, text, maxh, sizes, weight="Bold", italic=False, lead=1.25, maxw=MW, family="lora"):
    for s in sizes:
        f = lora(s, weight, italic) if family == "lora" else inter(s, weight)
        lines = wrap(d, text, f, maxw); lh = int(s * lead)
        if len(lines) * lh <= maxh: return f, lines, lh
    return f, lines, lh


def base(eyebrow, right="Follow for one every day", foot="A new one in the Hewn app every day · hewn.family"):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    d.text((X, 96), eyebrow, font=inter(30, "SemiBold"), fill=COP)
    if right and d.textlength(eyebrow, font=inter(30, "SemiBold")) + d.textlength(right, font=inter(28)) + 40 > MW:
        right = None
    if right:
        f = inter(28); d.text((W - X - d.textlength(right, font=f), 98), right, font=f, fill=MUTE)
    img.paste(_icon, (X, FOOT_Y), _icm)
    d.text((X + 92, FOOT_Y + 8), "Hewn", font=lora(34), fill=INK)
    d.text((X + 92, FOOT_Y + 50), foot, font=inter(24), fill=MUTE)
    return img, d


def draw_lines(d, x, y, lines, font, lh, fill):
    for ln in lines: d.text((x, y), ln, font=font, fill=fill); y += lh
    return y


# ---- morning ----
def charge_walk(hub, audience, verse, ref, walk):
    """hub e.g. 'RAMPART', audience e.g. 'for dads'."""
    img, d = base(f"TODAY’S {hub} · WALK WITH CHRIST")
    y = 190
    d.text((X, y), audience.upper(), font=inter(26, "SemiBold"), fill=MUTE); y += 60
    fv, lv, hv = fit(d, f"“{verse}”", 330, [46, 42, 38, 34], "SemiBold", True, 1.3)
    y = draw_lines(d, X, y, lv, fv, hv, INK) + 8
    d.text((X, y), ref.upper(), font=inter(26, "SemiBold"), fill=COP); y += 64
    d.line([X, y, W - X, y], fill=LINE, width=2); y += 44
    fw, lw, hw = fit(d, walk, FOOT_Y - 60 - y, [34, 32, 30, 28, 26], "Regular", False, 1.45, family="inter")
    draw_lines(d, X, y, lw, fw, hw, INK)
    return img


def charge_action(hub, section, audience, block_text, action):
    img, d = base(f"TODAY’S {hub} · {section.upper()}")
    y = 190
    d.text((X, y), audience.upper(), font=inter(26, "SemiBold"), fill=MUTE); y += 60
    fb, lb, hb = fit(d, block_text, 430, [36, 34, 32, 30, 28], "Regular", False, 1.45, family="inter")
    y = draw_lines(d, X, y, lb, fb, hb, INK) + 40
    d.line([X, y, W - X, y], fill=LINE, width=2); y += 44
    d.text((X, y), "TODAY’S ACTION", font=inter(28, "SemiBold"), fill=COP); y += 58
    fa, la, ha = fit(d, action, FOOT_Y - 60 - y, [58, 54, 50, 46, 42, 38], "Bold", False, 1.22)
    draw_lines(d, X, y, la, fa, ha, INK)
    return img


def prayer(hub, audience, text):
    img, d = base(f"TODAY’S {hub} · MORNING PRAYER")
    y = 220
    d.text((X, y), audience.upper(), font=inter(26, "SemiBold"), fill=MUTE); y += 70
    f, l, h = fit(d, text, FOOT_Y - 80 - y, [50, 46, 42, 38, 34], "Medium", True, 1.35)
    draw_lines(d, X, y, l, f, h, INK)
    return img


def strength(hub, audience, workout):
    img, d = base(f"TODAY’S {hub} · STRENGTH", foot="Hewn trains the body too · hewn.family")
    y = 230
    d.text((X, y), audience.upper(), font=inter(26, "SemiBold"), fill=MUTE); y += 70
    f, l, h = fit(d, workout, FOOT_Y - 80 - y, [54, 50, 46, 42, 38], "Bold", False, 1.25)
    draw_lines(d, X, y, l, f, h, INK)
    return img


def sunday():
    img, d = base("THE LORD’S DAY", right=None, foot="Hewn · family devotions every night · hewn.family")
    y = 400
    for ln, c in [("Be encouraged.", INK), ("Christ reigns.", COP)]:
        d.text((X, y), ln, font=lora(104), fill=c); y += 128
    y += 40
    f, l, h = fit(d, "Worship with your church family today.", 200, [56, 52], "SemiBold", False, 1.25)
    draw_lines(d, X, y, l, f, h, MUTE)
    return img


# ---- evening ----
def table_talk(question, who="MOM OR DAD ASKS"):
    img, d = base("TONIGHT’S TABLE TALK", foot="Table Talk is in the Hewn app every night · hewn.family")
    f, l, h = fit(d, question, 620, [78, 74, 70, 66, 62, 58])
    block = 74 + len(l) * h; y = (H - block) // 2 - 10
    d.text((X, y), who, font=inter(30, "SemiBold"), fill=MUTE); y += 74
    draw_lines(d, X, y, l, f, h, INK)
    return img


def devotion(title, ref, scripture_first, question):
    img, d = base("TONIGHT’S FAMILY DEVOTIONS", foot="Read · Talk · Pray · Sing — every night in Hewn")
    y = 190
    ft, lt, ht = fit(d, title, 200, [72, 66, 60])
    y = draw_lines(d, X, y, lt, ft, ht, INK) + 10
    d.text((X, y), ref.upper(), font=inter(26, "SemiBold"), fill=COP); y += 60
    fs, ls, hs = fit(d, f"“{scripture_first}”", 300, [38, 36, 34, 32], "Medium", True, 1.35)
    y = draw_lines(d, X, y, ls, fs, hs, INK) + 30
    d.line([X, y, W - X, y], fill=LINE, width=2); y += 44
    d.text((X, y), "TALK ABOUT IT", font=inter(28, "SemiBold"), fill=COP); y += 56
    fq, lq, hq = fit(d, question, FOOT_Y - 60 - y, [50, 46, 42, 38], "Bold", False, 1.22)
    draw_lines(d, X, y, lq, fq, hq, INK)
    return img


def hymn(title, lines, credit):
    img, d = base("THIS WEEK’S HYMN", foot="Sung together in Hewn family devotions all week")
    y = 300
    ft, lt, ht = fit(d, title, 260, [88, 80, 72])
    y = draw_lines(d, X, y, lt, ft, ht, INK) + 50
    for ln in lines:
        f, l, h = fit(d, ln, 200, [50, 46, 42], "Medium", True, 1.3)
        y = draw_lines(d, X, y, l, f, h, MUTE)
    y += 30
    d.text((X, y), credit, font=inter(26), fill=MUTE)
    return img


def feature(eyebrow, headline, sub, phone_path=None):
    """Did you know / The week ahead. phone_path: a phone screenshot on cream (900 wide)."""
    img, d = base(eyebrow, foot="Free for 14 days · hewn.family/get")
    y = 190
    f, l, h = fit(d, headline, 260 if phone_path else 520, [72, 66, 60, 56])
    y = draw_lines(d, X, y, l, f, h, INK) + 16
    fs, ls, hs = fit(d, sub, 140, [34, 32, 30], "Medium", family="inter", lead=1.4)
    y = draw_lines(d, X, y, ls, fs, hs, MUTE) + 20
    if phone_path:
        ph = Image.open(phone_path).convert("RGB")
        avail = FOOT_Y - 30 - y
        top = ph.crop((0, 0, ph.width, int(ph.width * 1.0)))  # upper part of the phone
        s = min(MW / top.width, avail / top.height)
        top = top.resize((int(top.width * s), int(top.height * s)), Image.LANCZOS)
        fade = Image.new("L", top.size, 255); fd = ImageDraw.Draw(fade)
        for i in range(120):
            fd.line([0, top.height - 120 + i, top.width, top.height - 120 + i], fill=int(255 * (1 - i / 120)))
        img.paste(top, ((W - top.width) // 2, y), fade)
    return img
