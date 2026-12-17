#!/usr/bin/env python3
"""渲染浅色背景终端风格截图（用于报告，符合评分标准'截图不要黑色背景'）"""
import sys, glob, os

FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
FONT_CJK = os.path.join(FONT_DIR, 'msyh.ttc')      # 中文/混合行
FONT_MONO = os.path.join(FONT_DIR, 'consola.ttf')  # 纯 ASCII 行（终端等宽）
FONT_BOLD = os.path.join(FONT_DIR, 'msyhbd.ttc')
from PIL import Image, ImageDraw, ImageFont

def pick_font(text, size):
    """中文或混合行用微软雅黑，纯 ASCII 行用 Consola 等宽"""
    if any(ord(ch) > 0x2E80 for ch in text):
        return ImageFont.truetype(FONT_CJK, size)
    return ImageFont.truetype(FONT_MONO, size)

BG = (253, 253, 250)      # 浅色背景
FG = (50, 50, 50)         # 正文
GREEN = (26, 111, 46)     # 成功/提示
BLUE = (28, 84, 158)      # 命令
GRAY = (120, 120, 120)

TITLE_H = 46
LINE_H = 30
PAD_X = 22
CHAR_W = 16.2  # 24px 等宽近似

def render(path, title, lines, min_cols=100):
    # lines: list of (text, color)
    ncols = max([min_cols] + [max(80, int(len(t) / 2 + 46)) for t, _ in lines])
    W = int(ncols * CHAR_W) + PAD_X * 2
    H = TITLE_H + PAD_X + LINE_H * len(lines) + PAD_X
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    # 标题栏
    d.rectangle([0, 0, W, TITLE_H], fill=(235, 233, 228))
    try:
        f_t = ImageFont.truetype(FONT_CJK, 22)
        f = None
        fm = ImageFont.truetype(FONT_MONO, 21)
    except Exception:
        f_t = f = fm = ImageFont.load_default()
    # 终端红黄绿点
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([18 + i * 30, TITLE_H // 2 - 8, 34 + i * 30, TITLE_H // 2 + 8], fill=c)
    d.text((W // 2 - len(title) * 9, 12), title, font=f_t, fill=(90, 90, 90))
    y = TITLE_H + PAD_X - 8
    for text, color in lines:
        f = pick_font(text, 21)
        d.text((PAD_X, y), text, font=f, fill=color)
        y += LINE_H
    img.save(path)
    print('saved', path, img.size)

if __name__ == '__main__':
    pass
