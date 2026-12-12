"""Planche d'une vague : une ligne par classe, nom sous chaque arme. Usage : python3 wave_sheet.py META.json STILLS_DIR OUT.jpg TITRE"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
meta = json.load(open(sys.argv[1], encoding="utf-8")); D = sys.argv[2]; OUT = sys.argv[3]; TITLE = sys.argv[4]
order = ["Katana", "Shuriken", "Fan", "Blowgun"]
fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
ft = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
CW, CH, TOP, LAB = 450, 300, 60, 50
rows = {c: [m for m in meta if m["ClassId"] == c] for c in order}
im = Image.new("RGB", (CW * 4, TOP + (CH + LAB) * 4), (14, 14, 18)); d = ImageDraw.Draw(im)
d.text((16, 12), TITLE, font=ft, fill=(240, 240, 240))
for r, c in enumerate(order):
    for k, m in enumerate(rows[c]):
        x, y = k * CW, TOP + r * (CH + LAB)
        im.paste(Image.open(f"{D}/{m['ItemId']}_34.png").convert("RGB").resize((CW, CH)), (x, y))
        d.text((x + 10, y + CH + 4), m["DisplayName"], font=fb, fill=(235, 235, 235))
        d.text((x + 10, y + CH + 28), f"{m['ClassName']} · {m['ItemId']}", font=fs, fill=(170, 170, 180))
im.save(OUT, quality=86)
