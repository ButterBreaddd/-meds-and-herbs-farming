# -*- coding: utf-8 -*-
"""生成「用小刀收割时额外掉草秆」的战利品修改器（联动农夫乐事 Farmer's Delight）。

## 原理
农夫乐事自己的做法（读它的 jar 确认）：
- 战利品修改器类型：`farmersdelight:add_item`
- 条件一：`minecraft:match_tool` + `items: "#farmersdelight:straw_harvesters"`
  （该标签 = `#farmersdelight:tools/knives`，即所有小刀）
- 条件二：`minecraft:block_state_property` 匹配方块（收割成熟小麦时还匹配 `age: "7"`）
- 然后给 `farmersdelight:straw`

我们直接复用它的 `add_item` 类型，不自己写代码。需要在
`data/neoforge/loot_modifiers/global_loot_modifiers.json` 里登记（命名空间是 neoforge）。

## 挑哪些作物掉草秆（按植物形态）

| 作物 | 掉不掉 | 理由 |
|---|---|---|
| **蒿** | ✅ | 蒿属是典型的直立草本，茎杆木质化少、又高又直，收完留一大把枯秆 |
| **棉花** | ✅ | 棉株是直立草本/亚灌木，摘完棉絮剩下硬挺的棉秆，现实中就是这么处理的 |
| **草木樨** | ✅ | 豆科牧草，本来就被人当干草/秸秆收，掉草秆非常合理 |
| 芦荟 | ❌ | 多肉植物，全是肥厚汁液叶，没有可用的干茎 |
| 罂粟 | ❌ | 茎细弱、蒴果为主，割下来基本是碎渣 |
| 颠茄 | ❌ | 柔软草质藤状，不成秆 |
| 洋甘菊 | ❌ | 矮小丛生，割完就是碎草屑 |
| 车前草 | ❌ | 贴地莲座叶，几乎没有立起来的茎 |

- 本模组的 `*_crop`：要求 `age` 到最高级（`lastStage`），即真正成熟时才给
- 本体的成品方块（如 `meds_and_herbs:artemisia`）：那本身就是成熟形态，不再限定 age

## 注意
- 全局 loot modifier 的清单只能放在 `data/neoforge/loot_modifiers/global_loot_modifiers.json`
  （命名空间是 **neoforge**，和 data_maps 一个道理；放自己命名空间下会被忽略）
- 这个文件是**合并**语义：NeoForge 会把所有 mod 的 entries 合到一起，
  不会覆盖农夫乐事原本那 37 条。
"""
import os
import json

RES = r"E:\文档\deepseek-harness\default-workspace\meds_and_herbs_farming\src\main\resources"
NS = "meds_and_herbs_farming"
PARENT = "meds_and_herbs"

# 作物 -> (最后一级 age, 本体成品方块名, 本体方块的额外属性条件或 None)
# 草木樨是两格高（half=upper/lower），只认下半，否则挖上面那半也会触发
STRAW_CROPS = {
    "artemisia_crop":    (4, "artemisia", None),
    "cotton_crop":       (6, "cotton", None),
    "sweet_clover_crop": (5, "sweet_clover", {"half": "lower"}),
}

STRAW = "farmersdelight:straw"
KNIFE_TAG = "#farmersdelight:straw_harvesters"


def W(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def modifier(block_id, props=None):
    """拼一个 add_item 型战利品修改器：小刀 + 指定方块（可带属性）→ 草秆。"""
    block_cond = {"condition": "minecraft:block_state_property", "block": block_id}
    if props:
        block_cond["properties"] = props
    return {
        # add_item 这个类型是农夫乐事注册的，没装农夫乐事就没有它，
        # 所以整个文件要先过一道「农夫乐事已加载」的条件，否则会解析失败。
        "neoforge:conditions": [
            {"type": "neoforge:mod_loaded", "modid": "farmersdelight"}
        ],
        "type": "farmersdelight:add_item",
        "conditions": [
            {"condition": "minecraft:match_tool",
             "predicate": {"items": KNIFE_TAG}},
            block_cond,
        ],
        "item": STRAW,
    }


def main():
    entries = []

    for crop, (last, parent_name, parent_props) in STRAW_CROPS.items():
        # 1) 本模组作物：要求长到最高一级（真正成熟）
        name = "straw_from_" + crop
        W(os.path.join(RES, "data", NS, "loot_modifiers", name + ".json"),
          modifier("%s:%s" % (NS, crop), {"age": str(last)}))
        entries.append("%s:%s" % (NS, name))

        # 2) 本体成品方块：本身就是成熟形态，不限定 age；
        #    但两格高的（草木樨）要限定 half=lower
        name2 = "straw_from_" + parent_name
        W(os.path.join(RES, "data", NS, "loot_modifiers", name2 + ".json"),
          modifier("%s:%s" % (PARENT, parent_name), parent_props))
        entries.append("%s:%s" % (NS, name2))

    # 全局清单必须放 neoforge 命名空间，内容是「合并」而非覆盖
    W(os.path.join(RES, "data", "neoforge", "loot_modifiers", "global_loot_modifiers.json"),
      {"replace": False, "entries": entries})

    print("生成 %d 个 loot_modifier:" % len(entries))
    for e in entries:
        print("  ", e)
    print("\n全局清单: data/neoforge/loot_modifiers/global_loot_modifiers.json")


if __name__ == "__main__":
    main()
