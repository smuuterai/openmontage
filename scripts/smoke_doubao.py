"""豆包 TTS 冒烟测试：加载 .env，合成一句短文案，验证 key 与音色可用。"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

# 加载 .env
for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())

from tools.audio.doubao_tts import DoubaoTTS  # noqa: E402

tool = DoubaoTTS()
print("status:", tool.get_status())
print("voice_type:", os.environ.get("DOUBAO_SPEECH_VOICE_TYPE"))

out = ROOT / "renders" / "doubao_test.mp3"
res = tool.execute({
    "text": "蟹庄园，鲜活直达，蟹卡全国通兑。",
    "output_path": str(out),
})

print("success:", res.success)
if res.success:
    print("output:", res.data.get("output"))
    print("audio_duration_seconds:", res.data.get("audio_duration_seconds"))
    print("task_status:", res.data.get("task_status"))
    print("cost_usd:", res.cost_usd)
else:
    print("error:", res.error)
    sys.exit(1)
