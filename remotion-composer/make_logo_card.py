"""Trim the calligraphy logo and wrap it as a rounded white card for ProductReveal."""
from PIL import Image, ImageDraw, ImageOps

SRC = r"C:\Users\smuut\Downloads\蟹庄园-1.jpg"
OUT = r"C:\Users\smuut\claude\OpenMontage\remotion-composer\public\xzy\logo-card.png"

img = Image.open(SRC).convert("RGB")
# trim white margins, keep a little breathing room
gray = ImageOps.invert(img.convert("L"))
bbox = gray.point(lambda p: 255 if p > 20 else 0).getbbox()
pad = 90
box = (max(bbox[0] - pad, 0), max(bbox[1] - pad, 0),
       min(bbox[2] + pad, img.width), min(bbox[3] + pad, img.height))
logo = img.crop(box)

# the ProductReveal frame is square — center the logo on a square white card
side = max(logo.size) + 120
card = Image.new("RGB", (side, side), (255, 255, 255))
card.paste(logo, ((side - logo.width) // 2, (side - logo.height) // 2))

mask = Image.new("L", card.size, 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, side - 1, side - 1], radius=80, fill=255)
card.putalpha(mask)
card.save(OUT)
print("saved", OUT, card.size)
