"""探测本账号可用的豆包 2.0(uranus) 音色，生成样音供试听。"""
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

from tools.audio.doubao_tts import DoubaoTTS  # noqa: E402

TEXT = "蟹庄园，鲜活直达，蟹卡全国通兑。中秋团圆，就送蟹庄园。"

# seed-tts-2.0 官方音色（uranus 家族）
CANDIDATES = [
    ("zh_female_vv_uranus_bigtts",     "vv 湾湾（女·亲和）"),
    ("zh_female_cancan_uranus_bigtts", "灿灿（女·甜美）"),
    ("zh_male_liufei_uranus_bigtts",   "刘飞（男·磁性）"),
    ("zh_male_m191_uranus_bigtts",     "云舟（男·沉稳）"),
]

tool = DoubaoTTS()
outdir = ROOT / "renders" / "voice_samples"
outdir.mkdir(parents=True, exist_ok=True)

ok, fail = [], []
for vid, label in CANDIDATES:
    out = outdir / f"{vid}.mp3"
    res = tool.execute({"text": TEXT, "voice_id": vid, "output_path": str(out)})
    if res.success:
        dur = res.data.get("audio_duration_seconds")
        ok.append((vid, label, dur))
        print(f"[OK]   {label:16} {vid}  ({dur}s)")
    else:
        msg = (res.error or "").split("Doubao TTS failed:")[-1].strip()
        fail.append((vid, msg))
        print(f"[FAIL] {label:16} {vid}  {msg}")

print("\n==== summary ====")
for vid, label, dur in ok:
    print(f"OK  {label}  -> renders/voice_samples/{vid}.mp3  ({dur}s)")
if fail:
    print(f"FAIL {len(fail)}: " + ", ".join(v for v, _ in fail))
