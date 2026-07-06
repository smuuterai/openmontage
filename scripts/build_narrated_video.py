"""生成温柔妈妈旁白 + 逐字字幕 + 背景画面的竖屏 Explainer props。
产物：public/xzy/narration.mp3 和 public/demo-props/xzy-narrated.json
"""
import json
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

# —— 旁白脚本（温柔妈妈调性）——
NARRATION = "秋风起，蟹脚痒。蟹庄园的大闸蟹，当天现捞，鲜活直达。一张蟹卡，全国门店通兑。中秋团圆，就送蟹庄园。"

# —— 背景画面场景：真实大闸蟹照片当背景 + 关键词大字（字幕在底部走全文）——
# 每段用占总时长的比例来切，精确同步交给逐字字幕
# 字段：(起比例, 止比例, 类型, 大字, 副标题, 背景图)
SCENES = [
    (0.00, 0.24, "hero", "蟹庄园", "秋风起 · 蟹脚痒", "xzy/stock/kaipan.jpg"),          # 暖光蒸笼(亮)开场
    (0.24, 0.56, "text", "当天现捞 鲜活直达", None, "xzy/stock/hairy_crab.jpg"),        # 满筐鲜蟹
    (0.56, 0.78, "text", "蟹卡 全国通兑", None, "xzy/stock/chinese_mitten_crab.jpg"),   # 正宗大闸蟹(替掉帝王蟹)
    (0.78, 1.00, "text", "中秋团圆 就送蟹庄园", None, "xzy/stock/steamed_crab.jpg"),     # 暖光蒸笼+秋叶 首尾呼应
]
BG = "#0F172A"
OVERLAY = 0.40  # 暗色蒙版透明度：低=照片更透，高=文字更清
# 暖金标题配色（大闸蟹/中秋暖调，替掉原冷青）
HERO_ACCENT = "#F5B942"
HERO_SUBTITLE = "#F0D9A8"

mp3 = ROOT / "remotion-composer" / "public" / "xzy" / "narration.mp3"
tool = DoubaoTTS()
res = tool.execute({"text": NARRATION, "output_path": str(mp3)})
if not res.success:
    print("TTS 失败:", res.error)
    sys.exit(1)

meta = json.loads((mp3.with_suffix(mp3.suffix + ".json")).read_text(encoding="utf-8"))
data = meta["data"]
sentences = data.get("sentences", [])
words = []
for s in sentences:
    for w in s.get("words", []):
        words.append(w)

# 总时长：优先用最后一个字的 endTime，退回 ffprobe 值
dur = res.data.get("audio_duration_seconds") or 0
if words:
    dur = max(dur, words[-1]["endTime"] + 0.4)

# 字幕：逐字 -> WordCaption(ms)
captions = [
    {"word": w["word"], "startMs": int(w["startTime"] * 1000), "endMs": int(w["endTime"] * 1000)}
    for w in words
    if w["word"].strip()
]

# 背景 cuts
cuts = []
for i, (a, b, kind, text, sub, bg_img) in enumerate(SCENES):
    ins, outs = round(a * dur, 2), round(b * dur, 2)
    common = {"id": f"s{i}", "source": "", "in_seconds": ins, "out_seconds": outs,
              "backgroundImage": bg_img, "backgroundOverlay": OVERLAY}
    if kind == "hero":
        cuts.append({**common, "type": "hero_title", "text": text, "subtitle": sub or "",
                     "accentColor": HERO_ACCENT, "subtitleColor": HERO_SUBTITLE,
                     "underlineColor": HERO_ACCENT})
    else:
        cuts.append({**common, "type": "text_card", "text": text, "color": "#F8FAFC"})

props = {
    "theme": "flat-motion-graphics",
    "cuts": cuts,
    "overlays": [],
    "captions": captions,
    "audio": {
        "narration": {"src": "xzy/narration.mp3", "volume": 1.0},
        "music": {"src": "xzy/bgm.mp3", "volume": 0.11, "offsetSeconds": 0,
                  "fadeInSeconds": 1.5, "fadeOutSeconds": 2.5, "loop": True},
    },
}

out = ROOT / "remotion-composer" / "public" / "demo-props" / "xzy-narrated.json"
out.write_text(json.dumps(props, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"旁白时长 {dur:.2f}s，字幕 {len(captions)} 字，场景 {len(cuts)} 段")
print("props:", out)
