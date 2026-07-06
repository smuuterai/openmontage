"""第二批选图：更亮的开场、真大闸蟹、蟹黄/蒸汽/家宴特写。"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())

from tools.graphics.pexels_image import PexelsImage  # noqa: E402

# 关键词 -> 保存名
QUERIES = {
    "steamed hairy crab": "kaipan",
    "crab steamer bamboo": "steamer2",
    "crab roe closeup": "roe2",
    "chinese crab feast table": "jiayan",
    "cooked crab plate": "plate2",
    "crab with ginger tea": "ginger",
    "fresh crab market": "market",
    "crab dumpling autumn": "autumn2",
}

tool = PexelsImage()
outdir = ROOT / "remotion-composer" / "public" / "xzy" / "stock"
outdir.mkdir(parents=True, exist_ok=True)

for q, name in QUERIES.items():
    out = outdir / f"{name}.jpg"
    res = tool.execute({"query": q, "orientation": "portrait", "per_page": 6, "output_path": str(out)})
    if res.success:
        print(f"[OK]   {name:10} <- {q}")
    else:
        print(f"[MISS] {name:10} <- {q}  {res.error}")
