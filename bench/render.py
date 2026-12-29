"""把 record.py 的原始浏览器帧按时间戳并排合成，输出无声 MP4 和循环 WebP。"""
import argparse
import bisect
import json
import math
import os
import subprocess
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = Path(os.environ["WINDIR"]) / "Fonts"
INK, TEXT, SUB, RED, GREEN = "#100c13", "#fff6ec", "#cabfc8", "#ff395b", "#66e1ae"
FPS = 60
LEAD = 1.5


# 复用 Windows 自带字体，计时数字使用等宽字。
@lru_cache(None)
def font(face, size):
    return ImageFont.truetype(str(FONT_DIR / face), size)


# 每一帧都使用浏览器实际输出的像素，不在页面内补画进度。
@lru_cache(6)
def capture(path):
    with Image.open(path) as image:
        return image.convert("RGB")


# 从同一起点回放，最后一笔读回后停止各自的计时器。
def frame(folder, runs, ms, zh):
    canvas = Image.new("RGB", (1920, 1080), INK)
    draw = ImageDraw.Draw(canvas)

    # 中英文共用版面，标题与数据分开排版。
    def text(x, y, label, size, color=TEXT, align="l", face="segoeuib.ttf"):
        if any("\u4e00" <= ch <= "\u9fff" for ch in label):
            face = "msyhbd.ttc"
        draw.text((x, y), label, fill=color, font=font(face, size), anchor=align + "m")

    done = ms >= max(r["end_ms"] for r in runs.values())
    draw.rounded_rectangle((64, 47, 79, 104), 6, RED)
    text(103, 73, "在 Chrome 里保存 10 笔订单" if zh else "Save 10 orders in Chrome", 57)
    text(1855, 76, "原速实录   /   每边 40 次 MCP 调用" if zh else "1× playback   /   40 MCP calls per side",
         32, SUB, "r")
    draw.line((64, 140, 1856, 140), fill="#483541", width=2)
    for app, name, x in [("official", "Chrome DevTools MCP", 64), ("bt", "BloodTab", 992)]:
        row = runs[app]
        index = max(0, bisect.bisect_right(row["frame_ms"], ms) - 1)
        image = capture(folder / f"{app}-{index:04}.png")
        canvas.paste(image, (x, 247))
        text(x, 195, name, 44, TEXT if app == "official" else RED)
        elapsed = min(max(ms, 0), row["end_ms"]) / 1000
        text(x + 864, 199, f"{elapsed:.2f} s", 58, GREEN if ms >= row["end_ms"] else TEXT, "r", "consolab.ttf")
    if done:
        delta = (runs["official"]["end_ms"] - runs["bt"]["end_ms"]) / 1000
        winner = "BloodTab" if delta > 0 else "Chrome DevTools MCP"
        if abs(delta) < 0.005:
            note = "两边均保存 10 笔，用时相差不到 0.01 秒" if zh else "Both saved 10 orders within 0.01 s of each other."
        elif zh:
            note = f"两边均保存 10 笔，{winner} 用时少 {abs(delta):.2f} 秒"
        else:
            note = f"10 saved on both sides. {winner} finished {abs(delta):.2f} s sooner."
    else:
        note = "读取页面   →   填单号   →   保存   →   核对结果" if zh else "Read page   →   Fill order ID   →   Save   →   Verify"
    text(64, 1008, note, 35, GREEN if done else TEXT)
    text(1856, 1010, "github.com/HMGeek/BloodTab", 29, SUB, "r", "consolab.ttf")
    return canvas


# 录制开头和末尾留时间读标题及结果，操作部分保持原速。
def render(folder, zh):
    runs = json.loads((folder / "record.json").read_text(encoding="utf8"))["results"]
    # 只有逐笔读回正确的订单号、保存状态和数量，才能在片尾显示完成。
    for app, run in runs.items():
        if len(run["orders"]) != 10:
            raise ValueError(f"{app}: incomplete recording")
        for i, order in enumerate(run["orders"], 1):
            row, count = order["returned"]
            if (row.splitlines()[:1] != [f"BT-{100 + i}"] or not row.endswith("✓ Saved")
                    or count != f"{i} / 10 saved"):
                raise ValueError(f"{app}: unexpected result for order {i}: {order['returned']}")
    duration = math.ceil(LEAD + max(row["end_ms"] for row in runs.values()) / 1000 + 2.5)
    out = folder / ("orders.zh-CN.mp4" if zh else "orders.mp4")
    with subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "png",
                           "-framerate", str(FPS), "-i", "-", "-c:v", "libx264", "-threads", "4",
                           "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE) as encoder:
        for i in range(FPS * duration):
            image = frame(folder, runs, 1000 * (i / FPS - LEAD), zh)
            image.save(encoder.stdin, format="PNG", compress_level=1)
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("MP4 encoding failed")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-vf", "fps=20,scale=960:540:flags=lanczos",
                    "-c:v", "libwebp_anim", "-loop", "0", "-quality", "84", str(out.with_suffix(".webp"))],
                   check=True)
    print(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--zh", action="store_true")
    args = parser.parse_args()
    render(args.folder, args.zh)
