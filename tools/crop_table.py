# -*- coding: utf-8 -*-
"""作物 id 与「本体成熟方块 / 种子」的对应关系，生成脚本和 Java 共用一份。"""

# crop 名（本模组方块 id 去掉 _crop） -> (最后一级 age, 本体成熟方块 id)
CROPS = {
    "aloe_crop":         (5, "meds_and_herbs:aloe"),
    "vinca_crop":        (5, "meds_and_herbs:vinca"),
    "belladonna_crop":   (6, "meds_and_herbs:belladonna"),
    "chamomile_crop":    (4, "meds_and_herbs:chamomile"),
    "artemisia_crop":    (4, "meds_and_herbs:artemisia"),
    "opium_crop":        (3, "meds_and_herbs:opium"),
    "cotton_crop":       (6, "meds_and_herbs:cotton"),
    "sweet_clover_crop": (5, "meds_and_herbs:sweet_clover"),
}

# 作物 -> 对应种子物品
SEEDS = {
    "aloe_crop": "aloe_seeds",
    "vinca_crop": "vinca_seeds",
    "belladonna_crop": "belladonna_seeds",
    "chamomile_crop": "chamomile_seeds",
    "artemisia_crop": "artemisia_seeds",
    "opium_crop": "opium_seeds",
    "cotton_crop": "cotton_seeds",
    "sweet_clover_crop": "sweet_clover_seeds",
}

# 本体成熟方块 -> 种子（收到成熟植物时掉落用）
MATURE_TO_SEED = {mature: "meds_and_herbs_farming:" + SEEDS[crop]
                  for crop, (_, mature) in CROPS.items()}
