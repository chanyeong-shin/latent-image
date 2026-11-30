"""2026-11-28 people consistency: the chosen new photographs (assets/concept/people_2026-11-28) into the game, made the way the
old ones were (sizes and treatment read off the files they replace):
  photo_mother_s1 -> Resources/Memory/photo_mother.png (1024 wide)
  crossing_s2     -> assets/documents/photos/frame1_mother_crossing.png, Story/frame1_positive.png (768x512) + frame1_negative (inverted)
  memorial_s2     -> assets/documents/photos/orig_memorial.png, Story/print_uncropped.png (1024x682)
  family_s2       -> assets/documents/photos/family.png, Story/projection_family.png (cropped to the three, faces lost in a soft
                     glow - the old treatment, 2026-11-23 "투사 사진 얼굴 가림" - and the mirror's cracks)"""
import os
import random
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageChops

H = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(H, "people_2026-11-28")
R = os.path.join(H, "..", "..", "unity", "Assets", "Resources")
DOC = os.path.join(H, "..", "documents", "photos")
rng = random.Random(5)


def load(n):
    return Image.open(os.path.join(P, n + ".png")).convert("RGB")


load("photo_mother_s1").resize((1024, 683), Image.LANCZOS).save(os.path.join(R, "Memory", "photo_mother.png"))

cr = load("crossing_s2")
cr.save(os.path.join(DOC, "frame1_mother_crossing.png"))
pos = ImageOps.grayscale(cr).convert("RGB").resize((768, 512), Image.LANCZOS)
pos.save(os.path.join(R, "Story", "frame1_positive.png"))
ImageOps.invert(pos).save(os.path.join(R, "Story", "frame1_negative.png"))

mem = load("memorial_s2")
mem.save(os.path.join(DOC, "orig_memorial.png"))
mem.resize((1024, 682), Image.LANCZOS).save(os.path.join(R, "Story", "print_uncropped.png"))

fam = load("family_s2")
fam.save(os.path.join(DOC, "family.png"))
x0, y0, x1, y1 = 200, 170, 1400, 970
pr = fam.crop((x0, y0, x1, y1)).resize((1536, 1024), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.2))
k = 1536 / (x1 - x0)
glow = Image.new("L", pr.size, 0)
gd = ImageDraw.Draw(glow)
for fx, fy, r in [(590, 390, 95), (915, 300, 110), (755, 760, 80)]:     # mother, father, the boy
    cx, cy = (fx - x0) * k, (fy - y0) * k
    gd.ellipse((cx - r * k * 1.1, cy - r * k * 1.3, cx + r * k * 1.1, cy + r * k * 1.3), fill=255)
glow = glow.filter(ImageFilter.GaussianBlur(45)).point(lambda v: min(245, int(v * 1.5)))
pr = Image.composite(Image.new("RGB", pr.size, (250, 226, 196)), pr, glow)
d = ImageDraw.Draw(pr)
for cx in (285, 760, 1230):                                              # the cracks the light comes through
    pts, x = [], cx
    for y in range(0, 1025, 40):
        x += rng.randint(-14, 14)
        pts.append((x, y))
    d.line(pts, fill=(30, 26, 24), width=2)
pr.save(os.path.join(R, "Story", "projection_family.png"))
print("applied")
