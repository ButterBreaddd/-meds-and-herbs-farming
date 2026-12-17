# -*- coding: utf-8 -*-
"""生成种子配方：**两个草药 → 四个种子**（用户定的方案）。

## 为什么这样不会和染料配方打架

本体 meds_and_herbs 的染料配方全部是「**1 个成品植物 → 1 个染料**」：
```
aloe_fruit   → orange_dye     belladonna  → purple_dye
chamomile    → yellow_dye     opium       → magenta_dye
sweet_clover → yellow_dye     vinca       → purple_dye
```
原版无序合成的匹配规则要求**材料数量完全一致**（多余物品会导致不匹配）。
我们的配方固定是 **2 个**草药，数量不同 → 两条配方互不干扰，
同一格物品不会「既压种子又做染料」。

## 配方
| 种子 | 材料 | 产出 |
|---|---|---|
| 芦荟种子 | aloe_fruit ×2 | 4 |
| 长春花种子 | vinca ×2 | 4 |
| 颠茄种子 | belladonna ×2 | 4 |
| 洋甘菊种子 | chamomile ×2 | 4 |
| 蒿种子 | artemisia ×2 | 4 |
| 罂粟种子 | opium ×2 | 4 |
| 棉花种子 | cotton_fiber ×2 | 4 |
| 草木樨种子 | sweet_clover ×2 | 4 |

> 蒿和车前草本体没有染料配方，用成品植物完全无冲突。
> 棉花也是（本体没有棉花染料）。
"""
import os
import json

RES = r"E:\文档\deepseek-harness\default-workspace\meds_and_herbs_farming\src\main\resources"
NS = "meds_and_herbs_farming"
D = os.path.join(RES, "data", NS)

# 每种种子：(原料 item，每种用多少个) ，固定 2 个原料 → 4 个种子
SEEDS = {
    "aloe_seeds":         "meds_and_herbs:aloe_fruit",
    "vinca_seeds":        "meds_and_herbs:vinca",
    "belladonna_seeds":   "meds_and_herbs:belladonna",
    "chamomile_seeds":    "meds_and_herbs:chamomile",
    "artemisia_seeds":    "meds_and_herbs:artemisia",
    "opium_seeds":        "meds_and_herbs:opium",
    "cotton_seeds":       "meds_and_herbs:cotton_fiber",
    "sweet_clover_seeds": "meds_and_herbs:sweet_clover",
}

COUNT_IN = 2   # 用两个草药
COUNT_OUT = 4  # 出四个种子


def W(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


# 先清掉旧配方（防止之前用零件材料的版本残留）
recipe_dir = os.path.join(D, "recipe")
if os.path.isdir(recipe_dir):
    for f in os.listdir(recipe_dir):
        if f.endswith(".json"):
            os.remove(os.path.join(recipe_dir, f))

for seed_name, material in SEEDS.items():
    W(os.path.join(recipe_dir, seed_name + ".json"), {
        "type": "minecraft:crafting_shapeless",
        "category": "misc",
        "ingredients": [{"item": material}] * COUNT_IN,
        "result": {"id": "%s:%s" % (NS, seed_name), "count": COUNT_OUT},
    })

print("写入 %d 个配方：%d 个原料 -> %d 个种子" % (len(SEEDS), COUNT_IN, COUNT_OUT))
for s, m in SEEDS.items():
    print("  %-22s %s ×%d -> %d" % (s, m.split(":")[1], COUNT_IN, COUNT_OUT))
