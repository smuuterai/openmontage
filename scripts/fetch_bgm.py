"""抓一段舒缓暖调 BGM（Pixabay 免费、无 key）。"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

from tools.audio.pixabay_music import PixabayMusic  # noqa: E402

tool = PixabayMusic()
out = ROOT / "remotion-composer" / "public" / "xzy" / "bgm.mp3"
for q in ["gentle warm chinese traditional", "calm emotional acoustic", "soft warm background"]:
    res = tool.execute({"query": q, "min_duration": 15, "max_duration": 90, "output_path": str(out)})
    if res.success:
        print("OK:", q, "->", out, res.data.get("duration") or "")
        break
    else:
        print("MISS:", q, "-", res.error)
