"""Make two truthful, phone-legible 1080x1920 cover candidates from our own final frames."""
from pathlib import Path
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P = Path(__file__).resolve().parents[1]
TL = json.loads((P / 'timeline.json').read_text()); SH = {r['shot']: r for r in TL['shots']}
FONT = P.parents[1] / 'studio/resources/Baloo2-ExtraBold.ttf'
out = P / 'master/covers'; out.mkdir(parents=True, exist_ok=True)
renders = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'renders'


def frame(shot, local):
    r = SH[shot]
    return Image.open(renders / f"shot_{r['index']:02d}" / f"f_{local:04d}.png").convert('RGB').resize((1080, 1920), Image.Resampling.LANCZOS)


def grad(w, h, strongest=.90, top=0.50):
    a = np.zeros((h, w, 4), np.uint8); ys = np.clip((np.linspace(0, 1, h) - top) / (1 - top), 0, 1) ** 1.25
    a[..., 3] = (ys[:, None] * strongest * 255).astype(np.uint8); a[..., 0:3] = [6, 11, 19]; return Image.fromarray(a, 'RGBA')


def fit(d, text, y, maxw, size, fill, stroke_fill=(8, 12, 20), sw=14, maxsize=180, anchor='mm', x=540):
    while size > 40:
        f = ImageFont.truetype(str(FONT), size)
        if d.textlength(text, font=f) <= maxw: break
        size -= 3
    d.text((x, y), text, font=f, anchor=anchor, fill=fill, stroke_width=sw, stroke_fill=stroke_fill)


def cover_a():
    im = frame('bakery', 134).convert('RGBA')
    im.alpha_composite(grad(1080, 1920, .94, .47))
    top = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); td = ImageDraw.Draw(top)
    f = ImageFont.truetype(str(FONT), 36); td.text((540, 96), 'M I D N I G H T   M A S K S', font=f, anchor='mm', fill=(255, 231, 174, 245), stroke_width=5, stroke_fill=(8, 12, 20, 235))
    td.rounded_rectangle((170, 142, 910, 200), radius=28, fill=(8, 14, 24, 190), outline=(240, 189, 98, 210), width=2); f2 = ImageFont.truetype(str(FONT), 31)
    td.text((540, 170), 'AN ORIGINAL CITY BANK SHORT', font=f2, anchor='mm', fill=(255, 255, 255, 235))
    im.alpha_composite(top); d = ImageDraw.Draw(im)
    fit(d, 'THEY SKIPPED', 1460, 930, 130, (255, 255, 255, 255)); fit(d, 'THE CASH', 1605, 930, 172, (255, 214, 104, 255))
    fit(d, 'They came for ONE yellow paper instead.', 1760, 920, 48, (255, 255, 255, 245), sw=9)
    im.convert('RGB').save(out / 'cover_a_they_skipped_the_cash.jpg', quality=94)


def cover_b():
    im = frame('deed', 112).convert('RGBA')
    # push image slightly so the masked eyes + deed sit above the type band
    im.alpha_composite(grad(1080, 1920, .93, .55))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(str(FONT), 36); d.text((540, 96), 'M I D N I G H T   M A S K S', font=f, anchor='mm', fill=(255, 231, 174, 245), stroke_width=5, stroke_fill=(8, 12, 20, 235))
    fit(d, 'ONE YELLOW', 1510, 930, 142, (255, 221, 121, 255)); fit(d, 'PIECE OF PAPER', 1665, 940, 122, (255, 255, 255, 255))
    fit(d, 'Worth more than everything in the vault.', 1795, 920, 47, (255, 255, 255, 245), sw=9)
    im.convert('RGB').save(out / 'cover_b_one_yellow_paper.jpg', quality=94)


if __name__ == '__main__':
    cover_a(); cover_b(); print('covers written', out)
