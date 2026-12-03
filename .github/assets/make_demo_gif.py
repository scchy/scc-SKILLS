#!/usr/bin/env python3
"""生成 README 演示 GIF:fast-dl-training 诊断过程(模拟终端会话)。

用法: python .github/assets/make_demo_gif.py
产物: .github/assets/demo-fast-dl-training.gif
依赖: Pillow(仅文档素材生成用,非 skill 运行时依赖)
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 810
BG = (24, 24, 37)
TITLE_BAR = (38, 38, 56)
FG = (205, 214, 244)
DIM = (127, 132, 156)
GREEN = (166, 227, 161)
YELLOW = (249, 226, 175)
CYAN = (137, 220, 235)
MAUVE = (203, 166, 247)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "demo-fast-dl-training.gif")

MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
CJK_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


def has_cjk(s):
    return any(ord(c) > 0x2E7F for c in s)


def font_for(s, size=21, bold=False):
    if has_cjk(s):
        return ImageFont.truetype(CJK_BOLD if bold else CJK, size)
    return ImageFont.truetype(MONO, size)


def render(lines):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 44], fill=TITLE_BAR)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([22 + i * 28, 16, 36 + i * 28, 30], fill=c)
    tf = font_for("kimi — fast-dl-training", 17)
    d.text((W / 2, 22), "kimi — fast-dl-training", font=tf, fill=DIM, anchor="mm")
    y = 66
    for text, color, bold in lines:
        if text:
            d.text((28, y), text, font=font_for(text, bold=bold), fill=color)
        y += 32
    return img


def main():
    frames = []
    durations = []
    lines = []

    def snap(ms):
        frames.append(render(lines))
        durations.append(ms)

    prompt = "用 fast-dl-training 诊断:我的 PyTorch 训练为什么 epoch 这么慢?先测基线。"
    for i in range(0, len(prompt) + 1, 2):
        lines[:] = [("› " + prompt[:i] + "▌", FG, False)]
        snap(50)
    snap(700)

    lines[:] = [("› " + prompt, FG, False), ("", DIM, False), ("» 加载 skill:fast-dl-training …", DIM, False)]
    snap(650)
    lines[-1] = ("✓ 已加载 skill:fast-dl-training", MAUVE, True)
    snap(500)

    blocks = [
        ("▍第 1 步 · 基线测量(不改任何代码)", CYAN, [
            ("$ python train.py --epochs 1 --profile", DIM),
            ("  epoch 214s · GPU 利用率 41%", FG),
        ]),
        ("▍第 2 步 · 时间分解", CYAN, [
            ("  train 82% │ eval 11% │ step 间隙 7%", FG),
            ("  → 瓶颈在数据管道,不在算子", YELLOW),
        ]),
        ("▍第 3 步 · 定位根因", CYAN, [
            ("  DataLoader:num_workers=0,pin_memory=False", FG),
            ("  → 预处理阻塞主进程,GPU 空转等数据", YELLOW),
        ]),
        ("▍第 4 步 · 最小处方", CYAN, [
            ("  num_workers=8 · pin_memory=True · prefetch_factor=4", FG),
        ]),
        ("▍第 5 步 · 验证(等价性 + 实测)", CYAN, [
            ("  loss 曲线一致 ✓", GREEN),
            ("  epoch 214s → 67s · GPU 41% → 93% · 提速 3.2×", GREEN),
        ]),
    ]
    for header, _hc, body in blocks:
        lines.append(("", DIM, False))
        lines.append((header, CYAN, True))
        snap(520)
        for text, color in body:
            lines.append((text, color, color in (GREEN,)))
            snap(430)
        snap(320)

    lines.append(("", DIM, False))
    lines.append(("› ▌", FG, False))
    snap(2600)

    frames[0].save(
        OUT,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    size_kb = os.path.getsize(OUT) / 1024
    print('{"status":"ok","out":"%s","frames":%d,"size_kb":%.0f}' % (OUT, len(frames), size_kb))


if __name__ == "__main__":
    main()
