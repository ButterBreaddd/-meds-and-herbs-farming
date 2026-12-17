# -*- coding: utf-8 -*-
"""生成三种模组图标候选：药瓶 + 锄头（像素风，512x512）。

素材：
  tools/icon_assets/bottle.png  —— 医疗与草药本体 mod_logo 里抠出的药瓶（10x14）
  tools/icon_assets/hoe.png     —— 用户给的锄头图标（16x16，内容在 2..13 列 / 1..14 行）

做法：在 32x32 逻辑像素画布上排布，再最近邻放大 16 倍到 512x512，保持像素颗粒感。
"""
import os

from PIL import Image

PROJ = r"E:\文档\deepseek-harness\default-workspace\meds_and_herbs_farming"
ASSETS = os.path.join(PROJ, "tools", "icon_assets")
OUT = os.path.join(PROJ, "icon_options")
GRID = 32
SCALE = 16  # 32 * 16 = 512


def load(name):
    return Image.open(os.path.join(ASSETS, name)).convert("RGBA")


def hexc(s):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def new_canvas():
    return Image.new("RGBA", (GRID, GRID), (0, 0, 0, 0))


def rounded_bg(canvas, fill, border=None, radius=5):
    """圆角矩形底，border 为 1px 描边（画在圆角矩形内侧）。"""
    w, h = canvas.size
    for y in range(h):
        for x in range(w):
            rx = min(x, w - 1 - x)
            ry = min(y, h - 1 - y)
            inside = True
            if rx < radius and ry < radius:
                d = (radius - rx - 0.5) ** 2 + (radius - ry - 0.5) ** 2
                if d > radius * radius:
                    inside = False
            if inside:
                canvas.putpixel((x, y), fill)
    if border is not None:
        for y in range(h):
            for x in range(w):
                if canvas.getpixel((x, y))[3] == 0:
                    continue
                edge = False
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < w and 0 <= ny < h) or canvas.getpixel((nx, ny))[3] == 0:
                        edge = True
                if edge:
                    canvas.putpixel((x, y), border)


def paste(canvas, sprite, x, y, outline=None):
    """把 sprite 贴到 (x, y)；outline 给外轮廓补 1px 描边（只画在原本透明处）。"""
    w, h = sprite.size
    if outline is not None:
        for sy in range(h):
            for sx in range(w):
                if sprite.getpixel((sx, sy))[3] == 0:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    cx, cy = x + sx + dx, y + sy + dy
                    if not (0 <= cx < canvas.width and 0 <= cy < canvas.height):
                        continue
                    if canvas.getpixel((cx, cy))[3] != 0:
                        continue
                    canvas.putpixel((cx, cy), outline)
    for sy in range(h):
        for sx in range(w):
            px = sprite.getpixel((sx, sy))
            if px[3] == 0:
                continue
            cx, cy = x + sx, y + sy
            if 0 <= cx < canvas.width and 0 <= cy < canvas.height:
                canvas.putpixel((cx, cy), px)


def save(canvas, name):
    os.makedirs(OUT, exist_ok=True)
    big = canvas.resize((GRID * SCALE, GRID * SCALE), Image.NEAREST)
    path = os.path.join(OUT, name)
    big.save(path)
    print("saved", path, big.size)


def sprout(c, x, y, color, color_d):
    """一小株两片叶子的嫩芽（3x3）。"""
    c.putpixel((x, y), color)
    c.putpixel((x - 1, y - 1), color_d)
    c.putpixel((x + 1, y - 1), color_d)
    c.putpixel((x - 1, y), color)
    c.putpixel((x + 1, y), color)


# ---------------------------------------------------------------- 方案 1：浅色徽章，锄头在瓶后
def variant1(bottle, hoe):
    c = new_canvas()
    rounded_bg(c, hexc("#f2e8d2"), border=hexc("#c8b089"), radius=5)
    # 背景淡格纹，像草纸
    for y in range(GRID):
        for x in range(GRID):
            if c.getpixel((x, y))[3] != 0 and (x + y) % 2 == 0:
                r, g, b, a = c.getpixel((x, y))
                c.putpixel((x, y), (r - 4, g - 4, b - 6, a))

    # 锄头在后：头露在瓶口上方偏右，柄斜着往下被瓶子挡住
    paste(c, hoe, 9, 0, outline=hexc("#f2e8d2"))
    # 药瓶在前，居中偏下
    paste(c, bottle, 11, 13, outline=hexc("#f2e8d2"))
    # 底部一条浅土色地线
    for x in range(6, 26):
        if c.getpixel((x, 28))[3] != 0:
            c.putpixel((x, 28), hexc("#d8c49c"))
    save(c, "icon_1.png")


# ---------------------------------------------------------------- 方案 2：深绿圆底徽章，瓶 + 锄并排
def variant2(bottle, hoe):
    c = new_canvas()
    rounded_bg(c, hexc("#17352a"), border=hexc("#d8c08a"), radius=5)
    # 内圈细金线
    for y in range(GRID):
        for x in range(GRID):
            if c.getpixel((x, y))[3] == 0:
                continue
            if min(x, GRID - 1 - x, y, GRID - 1 - y) == 2:
                c.putpixel((x, y), hexc("#2a5a45"))

    # 瓶子在左
    paste(c, bottle, 4, 10)
    # 锄头在右（原始斜向，头朝右上）
    paste(c, hoe, 15, 9)
    # 两株小嫩芽点缀
    sprout(c, 10, 26, hexc("#7fc98f"), hexc("#4f9d6b"))
    sprout(c, 23, 26, hexc("#7fc98f"), hexc("#4f9d6b"))
    save(c, "icon_2.png")


# ---------------------------------------------------------------- 方案 3：田垄小场景
def variant3(bottle, hoe):
    c = new_canvas()
    rounded_bg(c, hexc("#dfe9d3"), border=hexc("#a9bf95"), radius=5)

    soil_d = hexc("#4a3423")
    soil = hexc("#6b4a30")
    soil_l = hexc("#8a6440")
    grass = hexc("#5a9e5e")
    grass_d = hexc("#3c7a45")

    # 底部田垄（保留圆角裁剪）
    for y in range(23, GRID):
        for x in range(GRID):
            if c.getpixel((x, y))[3] == 0:
                continue
            if y == 23:
                c.putpixel((x, y), grass if x % 3 else grass_d)
            elif y == 24:
                c.putpixel((x, y), soil_l if x % 2 else soil)
            elif y % 3 == 0:
                c.putpixel((x, y), soil_d)
            else:
                c.putpixel((x, y), soil if (x + y) % 2 else soil_l)

    # 药瓶种在左边田里
    paste(c, bottle, 5, 11, outline=hexc("#dfe9d3"))
    # 锄头插在右边田里
    paste(c, hoe, 16, 10, outline=hexc("#dfe9d3"))
    # 田里的小苗
    sprout(c, 17, 22, hexc("#5a9e5e"), hexc("#3c7a45"))
    sprout(c, 25, 22, hexc("#5a9e5e"), hexc("#3c7a45"))
    save(c, "icon_3.png")


def main():
    bottle = load("bottle.png")
    hoe = load("hoe.png")
    print("bottle", bottle.size, "hoe", hoe.size)
    variant1(bottle, hoe)
    variant2(bottle, hoe)
    variant3(bottle, hoe)


if __name__ == "__main__":
    main()
