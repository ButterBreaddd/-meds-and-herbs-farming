# -*- coding: utf-8 -*-
"""生成作物 blockstate。

作物现在继承原版 CropBlock，AGE 属性固定 0..7（和原版小麦一样）。
各作物只长到自己的 lastStage，超出部分映射到最后一级模型
（正常游戏长到 lastStage 就会转成成品植物，这些档位永远看不到，
但 blockstate 必须把 0..7 全部写全，否则模型加载会报缺变体）。
"""
import os
import json

RES = r"E:\文档\deepseek-harness\default-workspace\meds_and_herbs_farming\src\main\resources"
NS = "meds_and_herbs_farming"
A = os.path.join(RES, "assets", NS)

# 原版 CropBlock 的 AGE 固定 0..7
MAX_AGE = 7
# crop -> (lastStage, 实际有几张不同贴图)
LAST = {
    "aloe_crop":         5,
    "vinca_crop":        5,
    "belladonna_crop":   6,
    "chamomile_crop":    4,
    "artemisia_crop":    4,
    "opium_crop":        3,
    "cotton_crop":       6,
    "sweet_clover_crop": 5,
}
# 每种作物现存的模型文件数（贴图/模型是按阶段做的）
MODEL_COUNT = {
    "aloe_crop":         6,
    "vinca_crop":        6,
    "belladonna_crop":   7,
    "chamomile_crop":    5,
    "artemisia_crop":    5,
    "opium_crop":        4,
    "cotton_crop":       7,
    "sweet_clover_crop": 6,
}


def W(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


for crop, last in LAST.items():
    n = MODEL_COUNT[crop]
    variants = {}
    for age in range(MAX_AGE + 1):
        # age 超出实际模型数时，复用最后一张
        model_age = min(age, n - 1)
        variants["age=%d" % age] = {
            "model": "%s:block/%s_age%d" % (NS, crop, model_age)
        }
    W(os.path.join(A, "blockstates", crop + ".json"), {"variants": variants})
    print("%-20s lastStage=%d, 模型 0..%d, blockstate 0..%d"
          % (crop, last, n - 1, MAX_AGE))
