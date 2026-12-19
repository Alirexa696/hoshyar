"""Second theming pass: new splash animation, modern icons, new fonts, login/about branding.
Runs after theme.py (colour recolour). Reads originals from work/ex/assets, writes to work/build/assets.
"""
import os, re, math, random, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, features

B = os.environ['WORK']
ROOT = os.path.dirname(B)
SRC = B + '/ex/assets'
OUT = B + '/build/assets'
RES = B + '/build/res_drawable'
FONTS = ROOT + '/branding/fonts'
GLY = ROOT + '/branding/glyphs'
os.makedirs(OUT, exist_ok=True)

if not features.check('raqm'):
    raise SystemExit('Pillow has no raqm support (needed for Persian text). Install libraqm0 + libfribidi0.')

GREEN = (14, 98, 48); G2 = (30, 142, 74); GDARK = (10, 66, 32)
RED = (255, 99, 99); GRN = (72, 214, 120); WHITE = (255, 255, 255); ORG = (255, 176, 64)
BOLD, MED, REG = 'tunisia bd_mrt.ttf', 'dubai-medium.ttf', 'far_farnaz.ttf'
LAT = 'montserrat-extrabold.ttf'

# ---------------------------------------------------------------- fonts
for f in os.listdir(FONTS):
    shutil.copyfile(f'{FONTS}/{f}', f'{OUT}/{f}')

def F(name, size):
    p = f'{FONTS}/{name}' if os.path.exists(f'{FONTS}/{name}') else f'{SRC}/{name}'
    return ImageFont.truetype(p, size)

def isfa(s): return re.search('[؀-ۿ]', s) is not None
def kw(s): return dict(direction='rtl', language='fa') if isfa(s) else {}
def T(d, xy, s, font, fill, anchor='mm'): d.text(xy, s, font=font, fill=fill, anchor=anchor, **kw(s))
def TW(s, font): return font.getlength(s, **kw(s))
def fa_digits(s): return s.translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))

def spaced(d, cx, cy, s, font, fill, gap):
    ws = [font.getlength(c) for c in s]; total = sum(ws) + gap * (len(s) - 1); x = cx - total / 2
    for c, w in zip(s, ws):
        d.text((x, cy), c, font=font, fill=fill, anchor='lm'); x += w + gap

# ---------------------------------------------------------------- glyphs
_g = {}
def glyph(name, px, color, alpha=1.0):
    if name not in _g: _g[name] = Image.open(f'{GLY}/{name}.png').convert('RGBA')
    g = _g[name].resize((int(px), int(px)), Image.LANCZOS)
    a = np.asarray(g)[..., 3].astype(float) * alpha
    out = np.zeros((int(px), int(px), 4), np.uint8); out[..., :3] = color; out[..., 3] = a.astype(np.uint8)
    return Image.fromarray(out, 'RGBA')

def put(base, img, cx, cy):
    base.alpha_composite(img, (int(round(cx - img.width / 2)), int(round(cy - img.height / 2))))

def save(img, name, jpg=False):
    p = f'{OUT}/{name}'
    img.convert('RGB').save(p, quality=95) if jpg else img.save(p)

LOGO_G = Image.open(B + '/build/logo_green.png'); LOGO_W = Image.open(B + '/build/logo_white.png')
def logo(img, h): return img.resize((int(img.width * h / img.height), int(h)), Image.LANCZOS)

# ---------------------------------------------------------------- round buttons
def round_btn(gname, state, size=90, d=76, h=None):
    S = 4; W = size * S; Hh = (h or size) * S
    im = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); cx, cy = W / 2, Hh / 2; r = d * S / 2
    sh = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((cx - r, cy - r + 3 * S, cx + r, cy + r + 3 * S), fill=(0, 40, 20, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3 * S)))
    if state == 1: fill, ring, gcol = (255, 255, 255, 255), G2 + (255,), GREEN
    else: fill, ring, gcol = (236, 241, 238, 255), (165, 190, 174, 255), (120, 148, 130)
    dr = ImageDraw.Draw(im); dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ring)
    r2 = r - 3 * S; dr.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), fill=fill)
    im = im.resize((size, h or size), Image.LANCZOS)
    put(im, glyph(gname, d * 0.52, gcol), size / 2, (h or size) / 2)
    return im

ROUND = {'arm1fff': 'shield-half', 'armfff': 'lock', 'disarmfff': 'lock-open', 'timarmaxfff': 'timer', 'voicefff': 'mic'}
for base, g in ROUND.items():
    for st in (1, 2): save(round_btn(g, st), f'{base}{st}.png')
save(round_btn('shield-half', 2, 89), 'arm1fff2refffffff.png')
save(round_btn('cpu', 1, 76, 70, 75), 'simcartupax.png')
save(round_btn('file-text', 1, 76, 70, 75), 'statusupax.png')

# ---------------------------------------------------------------- swap icon but keep baked text
def swap_icon(fn, gname, color, scale=1.0):
    im = Image.open(f'{SRC}/{fn}').convert('RGBA'); a = np.asarray(im).astype(int)
    rgb, al = a[..., :3], a[..., 3]
    mx, mn = rgb.max(2), rgb.min(2); sat = (mx - mn) / np.maximum(mx, 1)
    colored = (al > 40) & (sat > 0.3)
    if colored.sum() > 25:
        ys, xs = np.where(colored)
    else:
        rows = np.where((al > 40).any(1))[0]; start = prev = rows[0]; blocks = []
        for r in rows[1:]:
            if r - prev > 2: blocks.append((start, prev)); start = r
            prev = r
        blocks.append((start, prev)); y0 = blocks[0][0]; y1 = blocks[-2][1] if len(blocks) > 1 else blocks[0][1]
        ys, xs = np.where(al[y0:y1 + 1] > 40); ys = ys + y0
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    arr = np.asarray(im).copy(); arr[max(0, y0 - 1):y1 + 2, max(0, x0 - 1):x1 + 2, 3] = 0
    im = Image.fromarray(arr, 'RGBA')
    put(im, glyph(gname, (max(x1 - x0, y1 - y0) + 6) * scale, color), (x0 + x1) / 2, (y0 + y1) / 2)
    save(im, fn)

STATUS = {
    'ant0.png': ('signal-low', ORG), 'ant00.png': ('signal-low', RED), 'ant000.png': ('signal', WHITE),
    'ant2.png': ('signal-medium', GRN), 'ant3.png': ('signal-high', GRN),
    'charge0.png': ('wallet', RED), 'charge000.png': ('wallet', WHITE), 'charge1.png': ('wallet', GRN),
    'fuse0.png': ('triangle-alert', RED), 'fuse000.png': ('zap', WHITE), 'fuse1.png': ('zap', GRN),
    'power0.png': ('unplug', RED), 'power000.png': ('plug', WHITE), 'power1.png': ('plug-zap', GRN),
    'sp0.png': ('volume-x', RED), 'sp000.png': ('volume-2', WHITE), 'sp1.png': ('volume-2', GRN),
    'timeas0.png': ('clock', RED), 'timeas000.png': ('clock', WHITE), 'timeas1.png': ('clock', GRN),
    'offrel1.png': ('power', RED), 'onrel1.png': ('power', GRN),
    'timerrel1.png': ('timer', ORG), 'timerrel1_lah.png': ('timer', ORG), 'light on.png': ('power', WHITE),
}
for fn, (g, c) in STATUS.items(): swap_icon(fn, g, c)

# ---------------------------------------------------------------- bottom navigation icons (44x44)
NAV = {'homehkh': 'house', 'relhkh': 'toggle-right', 'sethkh': 'settings'}
for base, g in NAV.items():
    for st in (1, 2):
        im = Image.new('RGBA', (44, 44), (0, 0, 0, 0))
        if st == 2: ImageDraw.Draw(im).ellipse((0, 0, 43, 43), fill=(255, 255, 255, 56))
        put(im, glyph(g, 40, (255, 255, 255), 1.0 if st == 2 else 0.92), 22, 22)
        save(im, f'{base}{st}.png')

# ---------------------------------------------------------------- pill buttons
def pill(text, state, w=131, h=44):
    S = 4; im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); r = h * S // 2
    m = Image.new('L', (w * S, h * S), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=r, fill=255)
    if state == 2:
        t = np.linspace(0, 1, h * S)[:, None, None]
        c0 = np.array(G2, float); c1 = np.array(GREEN, float)
        grad = (c0 * (1 - t) + c1 * t) * np.ones((1, w * S, 1))
        fill = Image.fromarray(np.dstack([grad, np.full((h * S, w * S), 255)]).astype(np.uint8), 'RGBA'); tcol = (255, 255, 255)
    else:
        fill = Image.new('RGBA', (w * S, h * S), (255, 255, 255, 255)); tcol = GREEN
    im.paste(fill, (0, 0), m)
    if state == 1:
        inner = Image.new('L', (w * S, h * S), 0)
        ImageDraw.Draw(inner).rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=r, outline=255, width=int(2 * S))
        bord = Image.new('RGBA', (w * S, h * S), G2 + (255,)); im.paste(bord, (0, 0), inner)
    d = ImageDraw.Draw(im); fnt = F(BOLD, int(17 * S)); T(d, (w * S / 2, h * S / 2 - 1 * S), text, fnt, tcol)
    return im.resize((w, h), Image.LANCZOS)

for base, txt in {'addsr': 'افزودن', 'ok': 'تایید', 'cancel': 'لغو', 'userax': 'کاربر', 'timerax': 'تایمر روشن', 'adminax': 'مدیر'}.items():
    for st in (1, 2): save(pill(txt, st), f'{base}{st}.png')

# small action pills
def small_pill(g, st, color, w=55, h=44):
    S = 4; im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if st == 1: d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=h * S // 2, fill=(255, 255, 255, 255), outline=(205, 214, 208, 255), width=2 * S)
    else: d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=h * S // 2, fill=color + (255,))
    im = im.resize((w, h), Image.LANCZOS); put(im, glyph(g, 24, color if st == 1 else (255, 255, 255)), w / 2, h / 2); return im
save(small_pill('trash-2', 1, (229, 72, 77)), 'dellt1.png'); save(small_pill('trash-2', 2, (229, 72, 77)), 'dellt2.png')
save(small_pill('user-pen', 1, GREEN), 'editlt1.png'); save(small_pill('user-pen', 2, GREEN), 'editlt2.png')

# checkboxes
def checkbox(on, s=32):
    S = 4; im = Image.new('RGBA', (s * S, s * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if on: d.rounded_rectangle((0, 0, s * S - 1, s * S - 1), radius=8 * S, fill=G2 + (255,))
    else: d.rounded_rectangle((1 * S, 1 * S, s * S - 1 * S, s * S - 1 * S), radius=8 * S, fill=(255, 255, 255, 255), outline=(170, 190, 178, 255), width=2 * S)
    im = im.resize((s, s), Image.LANCZOS)
    if on: put(im, glyph('check', 22, (255, 255, 255)), s / 2, s / 2)
    return im
save(checkbox(False), 'checkboxax1.png'); save(checkbox(True), 'checkboxax2.png')

# login / sign-up tabs (70x70)
def tab(text, selected, size=21):
    S = 4; im = Image.new('RGBA', (70 * S, 70 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); fnt = F(BOLD, size * S)
    col = (30, 42, 36) if selected else (150, 160, 154); T(d, (35 * S, 33 * S), text, fnt, col)
    if selected:
        w = TW(text, fnt); d.rounded_rectangle((35 * S - w / 2 - 2 * S, 52 * S, 35 * S + w / 2 + 2 * S, 55 * S), radius=int(1.5 * S), fill=G2 + (255,))
    return im.resize((70, 70), Image.LANCZOS)
save(tab('ورود', True), 'sloginax.png'); save(tab('ورود', False), 'sloginax0.png')
save(tab('ثبت نام', True, 19), 'ssignax.png'); save(tab('ثبت نام', False, 19), 'ssignax0.png')

# small single icons
def flat(g, size, color, canvas=None):
    c = canvas or size; im = Image.new('RGBA', (c, c), (0, 0, 0, 0)); put(im, glyph(g, size, color), c / 2, c / 2); return im
save(flat('user', 96, (50, 62, 55), 120), 'user.png')
save(flat('fingerprint', 58, GREEN, 64), 'fingerprint-picture-17 copy.png')
save(flat('pencil', 42, (40, 52, 46), 48), 'icons8_edit_48px.png')
save(flat('cpu', 54, (40, 52, 46), 60), 'icons8_chip_card_60px.png')
cl = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); ImageDraw.Draw(cl).ellipse((8, 8, 504, 504), fill=G2 + (255,))
cl = cl.resize((128, 128), Image.LANCZOS); put(cl, glyph('clipboard-list', 72, (255, 255, 255)), 64, 64); save(cl, 'clipboard.png')

# hidden contact icons (links will be added later)
for fn in ('callt.png', 'callinsta.png', 'icons8_internet_96px.png', 'icons8_phone_52px.png'):
    save(Image.new('RGBA', Image.open(f'{SRC}/{fn}').size, (0, 0, 0, 0)), fn)
save(Image.new('RGBA', (363, 60), (0, 0, 0, 0)), 'blnk.png')

# ---------------------------------------------------------------- main page baked art (aslirfff.png)
p = f'{OUT}/aslirfff.png'; im = Image.open(p).convert('RGBA'); a = np.asarray(im).astype(int)
bg = tuple(int(x) for x in a[60, 30, :3]); d = ImageDraw.Draw(im)
# title bar
d.rectangle((70, 18, 440, 100), fill=bg + (255,))
S = 4; bar = Image.new('RGBA', (330 * S, 50 * S), (0, 0, 0, 0)); sh = Image.new('RGBA', bar.size, (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle((6 * S, 8 * S, 324 * S, 46 * S), radius=19 * S, fill=(0, 40, 20, 80)); bar.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4 * S)))
t = np.linspace(0, 1, 40 * S)[:, None, None]; grad = (np.array(G2, float) * (1 - t) + np.array(GREEN, float) * t) * np.ones((1, 316 * S, 1))
gi = Image.fromarray(np.dstack([grad, np.full((40 * S, 316 * S), 255)]).astype(np.uint8), 'RGBA'); mk = Image.new('L', gi.size, 0)
ImageDraw.Draw(mk).rounded_rectangle((0, 0, gi.width - 1, gi.height - 1), radius=19 * S, fill=255); bar.paste(gi, (7 * S, 3 * S), mk)
bar = bar.resize((330, 50), Image.LANCZOS); T(ImageDraw.Draw(bar), (165, 25), 'صفحه اصلی', F(BOLD, 24), (255, 255, 255)); im.alpha_composite(bar, (89 - 5, 33 - 5))
# rows: detect circles
band = a[:, 218:248, :3]; diff = (np.abs(band - np.array(bg)).sum(2) > 40).any(1)
ys = np.where(diff[400:880])[0] + 400; groups = []; s0 = prev = ys[0]
for y in ys[1:]:
    if y - prev > 5: groups.append((s0, prev)); s0 = prev = y
    else: prev = y
groups.append((s0, prev)); cy = [int((g0 + g1) / 2) for g0, g1 in groups if g1 - g0 > 40]
if len(cy) != 5: cy = [466, 553, 638, 723, 808]
names = ['voicefff', 'timarmaxfff', 'arm1fff', 'disarmfff', 'armfff']; label_side = ['r', 'l', 'r', 'l', 'r']
texts = ['شنود صدا', 'تایمر دزدگیر', 'نیمه فعال', 'غیرفعال', 'فعال']
for i, y in enumerate(cy):
    # labels first (find old text bbox)
    if label_side[i] == 'r': x0, x1 = 300, 420
    else: x0, x1 = 90, 214
    reg = a[y - 20:y + 20, x0:x1, :3]; dk = (reg.sum(2) < 330)
    if dk.any():
        yy, xx = np.where(dk); bx0, bx1, by0, by1 = xx.min() + x0, xx.max() + x0, yy.min() + y - 20, yy.max() + y - 20
        d.rectangle(((x0 - 6, y - 24, 470, y + 24) if label_side[i] == 'r' else (30, y - 24, x1 + 6, y + 24)), fill=bg + (255,))
        anchor_x = max(bx0, 318) if label_side[i] == 'r' else min(bx1, 198)
        T(d, (anchor_x, y + 1), texts[i], F(BOLD, 21), (38, 52, 44), 'lm' if label_side[i] == 'r' else 'rm')
    d.ellipse((258 - 50, y - 48, 258 + 50, y + 48), fill=bg + (255,))
for i in range(4): d.rectangle((255, cy[i] + 30, 261, cy[i + 1] - 30), fill=G2 + (255,))
for i, y in enumerate(cy):
    put(im, round_btn({'voicefff': 'mic', 'timarmaxfff': 'timer', 'arm1fff': 'shield-half', 'disarmfff': 'lock-open', 'armfff': 'lock'}[names[i]], 1, 90, 76), 258, y)
# bottom nav
for cx, g in ((97, 'toggle-right'), (250, 'house'), (407, 'settings')):
    for yy in range(910, 968):
        row = a[yy, 30, :3]; d.line((cx - 34, yy, cx + 34, yy), fill=tuple(int(v) for v in row) + (255,))
    put(im, glyph(g, 60, (255, 255, 255)), cx, 938)
im.save(p)

# ---------------------------------------------------------------- login header + remove baked contact row
p = f'{OUT}/aslil copy.png'; im = Image.open(p).convert('RGBA'); a = np.asarray(im).astype(int); d = ImageDraw.Draw(im)
for yy in range(24, 262): d.line((40, yy, 462, yy), fill=tuple(int(v) for v in a[yy, 8, :3]) + (255,))
put(im, logo(LOGO_W, 96), 251, 34 + 48)
T(d, (251, 160), 'ویراگستر', F(BOLD, 34), (255, 255, 255))
T(d, (251, 200), 'هوشیار', F(MED, 28), (214, 244, 226))
spaced(d, 251, 232, 'HOSHYAR', F(LAT, 12), (255, 255, 255, 190), 5)
d.rectangle((0, 785, 502, 940), fill=(255, 255, 255, 255))
im.save(p)

# small logo used on login (230x106)
la = Image.new('RGBA', (230, 106), (0, 0, 0, 0)); put(la, logo(LOGO_G, 92), 52, 53); d = ImageDraw.Draw(la)
T(d, (165, 36), 'ویراگستر', F(BOLD, 26), GREEN); T(d, (165, 68), 'هوشیار', F(MED, 22), (40, 52, 46)); spaced(d, 165, 92, 'HOSHYAR', F(LAT, 10), (90, 110, 98), 3)
save(la, 'logoax.png')

# ---------------------------------------------------------------- About page background
ab = Image.open(f'{OUT}/asliset1 back.png').convert('RGBA'); d = ImageDraw.Draw(ab)
put(ab, logo(LOGO_G, 150), 251, 100)
T(d, (251, 912), 'هوشیار', F(BOLD, 40), GREEN); spaced(d, 251, 954, 'HOSHYAR', F(LAT, 14), (60, 90, 72), 6)
save(ab, 'aboutviragost.png')

# ---------------------------------------------------------------- launcher icon (white logo on green)
# already produced by theme.py; keep.

# ---------------------------------------------------------------- splash animation (load1 (1..44).png, portrait, up to 360x760, stretched to the full screen)
W, H = 360, 760
fin = Image.new('RGBA', (W, H), (255, 255, 255, 255)); fd = ImageDraw.Draw(fin)
spaced(fd, W / 2, 190, 'VIRAGOSTAR', F(LAT, 30), (0, 0, 0, 255), 5)
put(fin, logo(LOGO_G, 250), W / 2, 372)
T(fd, (W / 2, 660), 'Version ' + os.environ.get('VERSION_NAME', '1.0.0'), F(LAT, 18), (70, 70, 70))
fa = np.asarray(fin).astype(int); fg = np.where((np.abs(fa[..., :3] - 255).sum(2) > 60))
rng = np.random.default_rng(7); n = 3200
idx = rng.choice(len(fg[0]), size=min(n, len(fg[0])), replace=False); ty, tx = fg[0][idx].astype(float), fg[1][idx].astype(float)
cols = fa[fg[0][idx], fg[1][idx], :3]
ang = rng.uniform(0, 2 * np.pi, len(idx)); rad = rng.uniform(40, 400, len(idx))
sx = W / 2 + np.cos(ang) * rad * 0.65; sy = H / 2 + np.sin(ang) * rad * 1.15
ease = lambda t: t * t * (3 - 2 * t)
# 44 frames (pack.py patches the app's loop to match); the last one stays on screen.
# Frame 1 is a copy of the final logo: if Android ever resets the finished animation to its first frame, the logo stays.
for k in range(43):
    t = min(1.0, k / 40.0); e = ease(t)
    swirl = (1 - e) * 0.9
    ca, sa = math.cos(swirl), math.sin(swirl)
    dx0, dy0 = sx - W / 2, sy - H / 2
    px = W / 2 + (dx0 * ca - dy0 * sa) * (1 - e) + (tx - W / 2) * e
    py = H / 2 + (dx0 * sa + dy0 * ca) * (1 - e) + (ty - H / 2) * e
    S = 2; fr = Image.new('RGBA', (W * S, H * S), (255, 255, 255, 255)); dd = ImageDraw.Draw(fr)
    r = (1.6 - 0.6 * e) * S
    for x, y, c in zip(px, py, cols):
        dd.ellipse((x * S - r, y * S - r, x * S + r, y * S + r), fill=tuple(int(v) for v in c) + (255,))
    fr = fr.resize((W, H), Image.LANCZOS)
    mix = float(np.clip((k - 30) / 12.0, 0, 1)); fr = Image.blend(fr, fin, mix) if mix > 0 else fr
    if k < 36: fr = fr.resize((W * 3 // 4, H * 3 // 4), Image.LANCZOS)   # moving dots: smaller = faster to load
    if k == 42: fr.save(f'{OUT}/load1 (1).png')
    fr.save(f'{OUT}/load1 ({k + 2}).png')
# clear replacement for the splash halo overlay (see patch_bal in pack.py)
save(Image.new('RGBA', (9, 16), (0, 0, 0, 0)), 'yu0.png')
# ---------------------------------------------------------------- settings list icons (ssg*.png): one style, colour per category
def _tile(c0, c1, S=160):
    t = np.linspace(0, 1, S); g = (t[None, :] + t[:, None]) / 2
    arr = np.zeros((S, S, 4), np.uint8)
    for k in range(3): arr[..., k] = (c0[k] * (1 - g) + c1[k] * g).astype(np.uint8)
    arr[..., 3] = 255
    m = Image.new('L', (S * 4, S * 4), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, S * 4 - 1, S * 4 - 1), radius=44 * 4, fill=255)
    out = Image.fromarray(arr, 'RGBA'); out.putalpha(m.resize((S, S), Image.LANCZOS)); return out

def _draw(fn):
    im = Image.new('RGBA', (640, 640), (0, 0, 0, 0)); fn(ImageDraw.Draw(im)); return im.resize((160, 160), Image.LANCZOS)

def _thermo(d):
    d.rounded_rectangle((270, 90, 370, 400), radius=50, outline='white', width=26); d.ellipse((215, 355, 425, 565), outline='white', width=26)
    d.ellipse((270, 410, 370, 510), fill='white'); d.rectangle((305, 190, 335, 430), fill='white')
def _info(d):
    d.ellipse((90, 90, 550, 550), outline='white', width=30); d.rounded_rectangle((300, 270, 340, 440), radius=18, fill='white'); d.ellipse((297, 175, 343, 221), fill='white')
def _userplus(d):
    d.ellipse((190, 110, 380, 300), outline='white', width=30); d.arc((100, 330, 470, 700), 180, 360, fill='white', width=30)
    d.line((470, 200, 470, 340), fill='white', width=30); d.line((400, 270, 540, 270), fill='white', width=30)

PAL = {'teal': ((20, 184, 166), (14, 143, 130)), 'indigo': ((108, 123, 255), (75, 84, 214)), 'amber': ((255, 176, 32), (224, 122, 0)),
       'violet': ((160, 107, 255), (123, 63, 224)), 'red': ((235, 80, 90), (185, 30, 45)), 'green': ((24, 160, 104), (10, 107, 67)),
       'slate': ((100, 120, 134), (62, 80, 92))}
SSG = {1: ('green', _userplus), 3: ('teal', 'clock'), 4: ('teal', 'radio-tower'), 5: ('slate', 'clipboard-list'), 6: ('teal', 'eye'),
       7: ('teal', _thermo), 8: ('teal', 'monitor'), 9: ('amber', 'lock'), 10: ('indigo', 'pencil'), 11: ('indigo', 'pencil'), 12: ('indigo', 'pencil'),
       13: ('violet', 'volume-2'), 14: ('violet', 'smartphone'), 15: ('red', 'trash-2'), 16: ('violet', _info)}
for n, (pal, gl) in SSG.items():
    t = _tile(*PAL[pal]); gi = _draw(gl) if callable(gl) else glyph(gl, 92, WHITE)
    put(t, gi, 80, 80); save(t, f'ssg{n}.png')

print('theme2 done')
