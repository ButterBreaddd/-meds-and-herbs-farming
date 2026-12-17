# -*- coding: utf-8 -*-
"""生成车前草的「分阶段生长」资源。

本体 `meds_and_herbs:plantago` 只有一张贴图、一个模型，没有生长阶段。
这里不自己画图，而是把本体模型**按比例缩小**做出 4 个阶段：
    age 0 → 缩到 35%（刚冒头）
    age 1 → 55%
    age 2 → 78%
    age 3 → 100%（完整）

做法：读 1.20.1 版（AFL-3.0）的 models/custom/plantago.json（与 1.21.1 版
models/block/plantago.json 的 elements 逐字节相同），把每个 element 的 from/to
绕底部中心 (8, 0, 8) 等比缩放，然后写成 meds_and_herbs_farming:block/plantago_crop_ageN。
贴图直接引用本体的 `meds_and_herbs:block/plantago` 与 `meds_and_herbs:item/plantago`，不用复制。
用 1.20.1 版作来源是为了让本模组复制的/派生的美术资源统一按 AFL-3.0 署名。

注意：缩放后要重算 UV 会对不齐，所以 UV 保持原样 —— 视觉上就是"小一号的同一株草"，
在 16x16 像素风里完全够用。
"""
import os
import json
import zipfile

JAR = r"D:\新建文件夹 (2)\meds_and_herbs-1.20.1-2.0.3.jar"
RES = r"E:\文档\deepseek-harness\default-workspace\meds_and_herbs_farming\src\main\resources"
NS = "meds_and_herbs_farming"
A = os.path.join(RES, "assets", NS)

# 阶段 -> 缩放比例（最后一次是完整大小）
SCALES = [0.35, 0.55, 0.78, 1.0]
PIVOT = (8.0, 0.0, 8.0)  # 绕方块底面中心缩放，让它"从地里长出来"


def W(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def load_parent_model():
    with zipfile.ZipFile(JAR) as z:
        raw = z.read("assets/meds_and_herbs/models/custom/plantago.json")
    m = json.loads(raw.decode("utf-8"))
    # 1.20.1 的 custom 模型不含 textures；补回本模组要引用的贴图 ID
    # （与 1.21.1 版 block/plantago.json 的贴图引用一致）
    m["textures"] = {
        "0": "meds_and_herbs:block/plantago",
        "particle": "meds_and_herbs:item/plantago",
    }
    m.setdefault("render_type", "cutout")
    return m


def scale_point(p, s):
    return [round(PIVOT[i] + (p[i] - PIVOT[i]) * s, 3) for i in range(3)]


def scale_model(src, s):
    """等比缩放所有 element；rotation 的 origin 也要跟着缩放。"""
    m = {
        "credit": "scaled from meds_and_herbs:block/plantago",
        "render_type": src.get("render_type", "cutout"),
        "textures": dict(src.get("textures", {})),
        "elements": [],
    }
    # 保证 particle 指向本体贴图
    m["textures"].setdefault("particle", "meds_and_herbs:block/plantago")

    for el in src.get("elements", []):
        e = dict(el)
        e["from"] = scale_point(el["from"], s)
        e["to"] = scale_point(el["to"], s)
        if "rotation" in el and "origin" in el["rotation"]:
            r = dict(el["rotation"])
            r["origin"] = scale_point(r["origin"], s)
            e["rotation"] = r
        # UV 保持不变，避免贴图错位成乱码
        m["elements"].append(e)
    return m


def main():
    src = load_parent_model()
    print("本体模型 elements:", len(src.get("elements", [])))

    bs = {}
    for age, s in enumerate(SCALES):
        model = scale_model(src, s)
        W(os.path.join(A, "models", "block", "plantago_crop_age%d.json" % age), model)
        bs["age=%d" % age] = {"model": "%s:block/plantago_crop_age%d" % (NS, age)}

    # 与作物一致：age 0..7 全写，超出阶段数的复用最后一档
    variants = {}
    for age in range(8):
        variants["age=%d" % age] = bs["age=%d" % min(age, len(SCALES) - 1)]
    W(os.path.join(A, "blockstates", "plantago_crop.json"), {"variants": variants})

    print("写出 %d 个阶段模型 + blockstate（缩放 %s）" % (len(SCALES), SCALES))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
