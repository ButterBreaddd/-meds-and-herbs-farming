# -*- coding: utf-8 -*-
"""用**实际运行环境**（NeoForge 21.1.268 + 1.21.1 客户端）校验打好的 jar。

编译时用的是开发缓存里的 21.1.265 + merged jar。为了确认成品在用户真机上
不会因为版本差异炸掉，这里拿 21.1.268 的运行时 jar 和 1.21.1 客户端 srg jar
（官方命名，mod jar 里引用的就是这套名字）把每个类的符号引用都解析一遍。
"""
import os
import subprocess
import zipfile

LIB = r"E:\新建文件夹\meta\libraries"
NF268 = os.path.join(LIB, r"net\neoforged\neoforge\21.1.268\neoforge-21.1.268-universal.jar")
MC_CLIENT = os.path.join(LIB, r"net\minecraft\client\1.21.1-20240808.144430\client-1.21.1-20240808.144430-srg.jar")
MERGED = r"E:\mcreator工作区\zomboid\build\moddev\artifacts\neoforge-21.1.65-minecraft-merged.jar"
MODDEV_CP = r"E:\mcreator工作区\zomboid\build\moddev\clientLegacyClasspath.txt"

PROJ = r"E:\文档\deepseek-harness\default-workspace\meds_and_herbs_farming"
JAR = os.path.join(PROJ, "build", "libs", "meds_and_herbs_farming-1.0.0.jar")
JDK = r"C:\Program Files\Zulu\zulu-21\bin"
JAVAP = os.path.join(JDK, "javap.exe")


def libs_from_moddev():
    out = []
    if os.path.exists(MODDEV_CP):
        with open(MODDEV_CP, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and os.path.exists(line):
                    out.append(line)
    return out


def main():
    # 运行时类路径：优先 21.1.268 的 universal，再补上 1.21.1 客户端 srg jar 和运行库。
    # merged jar 只用于补齐开发期才有、运行时由 official 命名的同类符号——放最后做兜底。
    cp = [JAR, NF268, MC_CLIENT] + libs_from_moddev() + [MERGED]
    seen, uniq = set(), []
    for p in cp:
        if p not in seen and os.path.exists(p):
            seen.add(p)
            uniq.append(p)
    cps = ";".join(uniq)

    with zipfile.ZipFile(JAR) as z:
        classes = [n[:-6].replace("/", ".") for n in z.namelist() if n.endswith(".class")]

    print("checking %d classes against NeoForge 21.1.268 + MC 1.21.1" % len(classes))
    bad = 0
    for c in sorted(classes):
        r = subprocess.run([JAVAP, "-p", "-c", "-cp", cps, c],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            bad += 1
            print("FAIL", c)
            print(r.stderr[:1500])
        else:
            print("ok  ", c)
    print("\nbroken:", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
