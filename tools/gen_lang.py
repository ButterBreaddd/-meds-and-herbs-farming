# -*- coding: utf-8 -*-
"""生成本模组的语言文件（中文必须由 UTF-8 源文件写入，别经过 PowerShell here-string）。

命名对齐本体 meds_and_herbs 1.21.1 的中文名：
  vinca=长春花  belladonna=颠茄  sweet_clover=草木樨  chamomile=洋甘菊
  artemisia=蒿  opium=罂粟  aloe=芦荟  cotton=棉花
"""
import os
import json

RES = r"E:\文档\deepseek-harness\default-workspace\meds_and_herbs_farming\src\main\resources"
NS = "meds_and_herbs_farming"
A = os.path.join(RES, "assets", NS)


def W(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


# 作物 -> (中文, 英文)
CROPS = {
    "aloe_crop":         ("芦荟",   "Aloe"),
    "vinca_crop":        ("长春花", "Vinca"),
    "belladonna_crop":   ("颠茄",   "Belladonna"),
    "chamomile_crop":    ("洋甘菊", "Chamomile"),
    "artemisia_crop":    ("蒿",     "Artemisia"),
    "opium_crop":        ("罂粟",   "Opium"),
    "cotton_crop":       ("棉花",   "Cotton"),
    # 用户指定：甜三叶改叫草木樨
    "sweet_clover_crop": ("草木樨", "Sweet Clover"),
}

SEEDS = {
    "aloe_seeds":         ("芦荟种子",     "Aloe Seeds"),
    "vinca_seeds":        ("长春花种子",   "Vinca Seeds"),
    "belladonna_seeds":   ("颠茄种子",     "Belladonna Seeds"),
    "chamomile_seeds":    ("洋甘菊种子",   "Chamomile Seeds"),
    "artemisia_seeds":    ("蒿种子",       "Artemisia Seeds"),
    "opium_seeds":        ("罂粟种子",     "Opium Seeds"),
    "cotton_seeds":       ("棉花种子",     "Cotton Seeds"),
    "sweet_clover_seeds": ("草木樨种子",   "Sweet Clover Seeds"),
}

zh, en = {}, {}
for crop, (cn, enname) in CROPS.items():
    zh["block.%s.%s" % (NS, crop)] = cn + "作物"
    en["block.%s.%s" % (NS, crop)] = enname + " Crop"
for seed, (cn, enname) in SEEDS.items():
    zh["item.%s.%s" % (NS, seed)] = cn
    en["item.%s.%s" % (NS, seed)] = enname


W(os.path.join(A, "lang", "zh_cn.json"), zh)
W(os.path.join(A, "lang", "en_us.json"), en)
print("lang zh=%d en=%d" % (len(zh), len(en)))
print("草木樨:", zh.get("block.%s.sweet_clover_crop" % NS), "/", zh.get("item.%s.sweet_clover_seeds" % NS))
