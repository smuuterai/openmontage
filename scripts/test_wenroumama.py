"""确认「温柔妈妈」音色可用并生成样音。"""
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

VOICE = "zh_female_wenroumama_uranus_bigtts"
TEXT = "蟹庄园，鲜活直达，蟹卡全国通兑。中秋团圆，就送蟹庄园。"

tool = DoubaoTTS()
out = ROOT / "renders" / "voice_samples" / f"{VOICE}.mp3"
res = tool.execute({"text": TEXT, "voice_id": VOICE, "output_path": str(out)})

if res.success:
    print("OK", VOICE)
    print("duration:", res.data.get("audio_duration_seconds"), "s")
    print("file:", out)
else:
    msg = (res.error or "").split("Doubao TTS failed:")[-1].strip()
    print("FAIL:", msg)
    sys.exit(1)
