"""Ajoute les étiquettes (skin, rareté, animation) aux images et encode la vidéo. Usage: python3 overlay_video.py DIR OUT.mp4 TITRE"""
import sys, os, glob, subprocess
from PIL import Image, ImageDraw, ImageFont
D, OUT, TITLE = sys.argv[1], sys.argv[2], sys.argv[3]
lines = open(os.path.join(D, "labels.txt"), encoding="utf-8").read().splitlines()
labels = [l for l in lines if not l.startswith("#")]
skins = [s.split("=") for s in lines[-1][1:].split("|")]
COL = {"Rare": (80, 160, 255), "Epique": (190, 90, 255), "Legendaire": (255, 170, 40), "Mythique": (255, 70, 110),
       "Commun": (200, 200, 200), "Épique": (190, 90, 255), "Légendaire": (255, 170, 40), "Divin": (255, 236, 180)}
RN = {"Rare": "Rare", "Epique": "Épique", "Legendaire": "Légendaire", "Mythique": "Mythique", "Commun": "Commun",
      "Épique": "Épique", "Légendaire": "Légendaire", "Divin": "Divin"}
fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
tmp = os.path.join(D, "lab"); os.makedirs(tmp, exist_ok=True)
fr = sorted(glob.glob(os.path.join(D, "f*.png")))
for i, f in enumerate(fr):
    im = Image.open(f).convert("RGB"); W, H = im.size; d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 34), fill=(12, 12, 16))
    d.text((12, 5), TITLE, font=fb, fill=(235, 235, 235))
    an = labels[i] if i < len(labels) else ""
    tw = d.textlength(an, font=fb); d.text((W - tw - 14, 5), an, font=fb, fill=(255, 210, 120))
    for k, (sid, name, rar) in enumerate(skins):
        x = 12 + (k % 2) * W // 2; y = 42 + (k // 2) * (H - 34) // 2
        d.text((x, y), name, font=fb, fill=(240, 240, 240))
        d.text((x, y + 26), RN[rar], font=fs, fill=COL[rar])
    im.save(os.path.join(tmp, f"g{i:04d}.jpg"), quality=90)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "15", "-i", os.path.join(tmp, "g%04d.jpg"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", OUT], check=True)
print("VIDEO", OUT, len(fr))
