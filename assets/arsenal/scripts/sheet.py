import sys, glob
from PIL import Image
fs = sys.argv[2:]; ims = [Image.open(f).convert("RGB") for f in fs]
cols = 2; W = max(i.width for i in ims); H = max(i.height for i in ims)
rows = (len(ims) + cols - 1) // cols
c = Image.new("RGB", (W * cols, H * rows))
for k, i in enumerate(ims): c.paste(i, ((k % cols) * W, (k // cols) * H))
c.save(sys.argv[1], quality=85)
