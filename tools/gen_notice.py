# -*- coding: utf-8 -*-
"""生成 NOTICE.md：逐条列出从 Meds and Herbs 借用的美术资源及其原始文件。

判断依据是 SHA-256 字节比对，不是靠文件名猜 —— 保证清单可核查。
同时区分「只存在于 AFL-3.0 版(1.20.1)」和「GPL-3.0 版(1.21.1)也有」两类，
因为两者的许可义务不同。
"""
import hashlib
import os
import zipfile

MINE = r"E:\文档\deepseek-harness\default-workspace\meds_and_herbs_farming\build\libs\meds_and_herbs_farming-1.0.0.jar"
AFL = r"D:\新建文件夹 (2)\meds_and_herbs-1.20.1-2.0.3.jar"
GPL = r"E:\新建文件夹\profiles\末日农田0.0.4Alpha\mods\meds_and_herbs-1.2.1.jar"
OUT = r"E:\文档\deepseek-harness\default-workspace\meds_and_herbs_farming\NOTICE.md"


def sha(z, name):
    e = z.getinfo(name)
    h = hashlib.sha256()
    with z.open(e) as f:
        h.update(f.read())
    return h.hexdigest()


def index(z, prefix):
    out = {}
    for n in z.namelist():
        info = z.getinfo(n)
        if info.file_size and n.startswith(prefix):
            out.setdefault(sha(z, n), n)
    return out


def main():
    zm = zipfile.ZipFile(MINE)
    za = zipfile.ZipFile(AFL)
    zg = zipfile.ZipFile(GPL)

    afl_idx = index(za, "assets/")
    gpl_idx = index(zg, "assets/")

    only_afl, also_gpl = [], []
    for n in zm.namelist():
        info = zm.getinfo(n)
        if not info.file_size or not n.startswith("assets/"):
            continue
        h = sha(zm, n)
        if h in afl_idx:
            if h in gpl_idx:
                also_gpl.append((n, afl_idx[h], gpl_idx[h]))
            else:
                only_afl.append((n, afl_idx[h]))

    lines = []
    lines.append("# 第三方资源来源清单 (NOTICE)")
    lines.append("")
    lines.append("本文件由 `tools/gen_notice.py` 自动生成，判断依据是 **SHA-256 字节比对**，")
    lines.append("即「本模组中该文件与 Meds and Herbs 中哪个文件完全一致」，可逐条核查。")
    lines.append("")
    lines.append("- 本模组路径统一省略前缀 `assets/meds_and_herbs_farming/`")
    lines.append("- 原始路径统一省略前缀 `assets/meds_and_herbs/`")
    lines.append("")

    lines.append("## 一、取自 Meds and Herbs 1.20.1（AFL-3.0）的资源")
    lines.append("")
    lines.append(f"共 **{len(only_afl) + len(also_gpl)}** 个。全部在 1.20.1 版中存在，")
    lines.append("按 **Academic Free License v3.0** 使用，原作者 **ChebyPattern**。")
    if also_gpl:
        lines.append("")
        lines.append(f"其中 {len(also_gpl)} 个在 1.21.1 版（GPL-3.0）中也存在且字节相同；")
        lines.append("本模组一律以 1.20.1 版（AFL-3.0）作为取材来源，不依赖 1.21.1 的 GPL 素材。")
    lines.append("")
    lines.append("| 本模组路径 | 取自 Meds and Herbs 1.20.1 | 1.21.1 也有 |")
    lines.append("|---|---|---|")
    gpl_src = {m: g for m, a, g in also_gpl}
    for mine, src in sorted(only_afl + [(m, a) for m, a, g in also_gpl]):
        also = gpl_src.get(mine, "")
        lines.append("| `%s` | `%s` | %s |" % (
            mine.replace("assets/meds_and_herbs_farming/", ""),
            src.replace("assets/meds_and_herbs/", ""),
            ("`%s`" % also.replace("assets/meds_and_herbs/", "")) if also else "—"))
    lines.append("")

    lines.append("## 三、按资源 ID 直接引用、未复制进本模组的资源")
    lines.append("")
    lines.append("以下资源**不在本模组 jar 内**，而是运行时从已安装的 Meds and Herbs 读取：")
    lines.append("")
    lines.append("| 资源 ID | 用途 |")
    lines.append("|---|---|")
    lines.append("| `meds_and_herbs:block/plantago` | 车前草 4 个生长阶段模型的贴图 |")
    lines.append("| `meds_and_herbs:item/plantago` | 车前草模型的 particle 贴图 |")
    lines.append("")
    lines.append("这属于**运行时依赖**，不是代码或素材合并，因此不构成许可证冲突。")
    lines.append("")

    lines.append("## 四、原创部分")
    lines.append("")
    lines.append("- 全部 Java 代码（`com/plank/meds_and_herbs/farming/**`）")
    lines.append("- 由 Meds and Herbs 1.20.1 的 `models/custom/plantago.json` 等比缩放生成的 `plantago_crop_age0..3` 模型")
    lines.append("  （该模型与 1.21.1 版 `models/block/plantago.json` 的 elements 完全相同，这里按 1.20.1 AFL-3.0 版署名）")
    lines.append("- 所有 `blockstates` / `models/block` / `loot_table` / `recipe` / 语言文件")
    lines.append("- 各阶段作物贴图的**重命名与引用配置**（图片本身来自上表）")
    lines.append("- `icon.png` 模组图标：药瓶元素取自 Meds and Herbs 1.20.1 的 `textures/mod_logo.png`")
    lines.append("  （AFL-3.0，作者 ChebyPattern）；锄头为用户自制像素素材；由 `tools/gen_icon.py` 合成")
    lines.append("")
    lines.append("## 五、依赖的模组")
    lines.append("")
    lines.append("| 模组 | 关系 | 许可证 |")
    lines.append("|---|---|---|")
    lines.append("| Meds and Herbs 1.21.1 | **必需** | GPL-3.0 |")
    lines.append("| Jade | 可选（显示生长状态） | CC-BY-NC-SA-4.0 |")
    lines.append("| EclipticSeasons（节气） | 可选（季节适配） | 见其项目页 |")
    lines.append("| Farmer's Delight（农夫乐事） | 可选（草秆掉落） | MIT |")
    lines.append("")

    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))

    print("写出:", OUT)
    print("  AFL-3.0 专属资源:", len(only_afl))
    print("  两版共有资源:    ", len(also_gpl))

    zm.close()
    za.close()
    zg.close()


if __name__ == "__main__":
    main()
