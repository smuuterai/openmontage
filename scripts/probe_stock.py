"""探测 Pexels 图库里蟹/海鲜/中秋相关竖图的可用性，下载备选。"""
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

QUERIES = [
    "hairy crab", "steamed crab", "chinese mitten crab",
    "crab dish", "seafood feast", "crab roe", "mid-autumn festival",
]

tool = PexelsImage()
outdir = ROOT / "remotion-composer" / "public" / "xzy" / "stock"
outdir.mkdir(parents=True, exist_ok=True)

for q in QUERIES:
    out = outdir / f"{q.replace(' ', '_')}.jpg"
    res = tool.execute({"query": q, "orientation": "portrait", "per_page": 5, "output_path": str(out)})
    if res.success:
        d = res.data
        print(f"[OK]   {q:22} -> {out.name}  (来源图 id={d.get('photo_id') or d.get('id')}, 摄影 {d.get('photographer','?')})")
    else:
        print(f"[MISS] {q:22} {res.error}")
