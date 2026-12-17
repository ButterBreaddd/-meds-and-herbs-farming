# -*- coding: utf-8 -*-
"""离线打包 meds_and_herbs_farming。

本机 gradle 连不上 maven.neoforged.net，所以直接拿本地已有缓存编译：
  - 合并版 Minecraft jar（由 moddev 生成）
  - NeoForge universal jar
  - moddev 生成的 clientLegacyClasspath.txt 里的全部运行时库
"""
import os
import shutil
import subprocess
import sys

PROJ = r"E:\文档\deepseek-harness\default-workspace\meds_and_herbs_farming"
BUILD = os.path.join(PROJ, "build")
CLASSES = os.path.join(BUILD, "classes")
LIBOUT = os.path.join(BUILD, "libs")
CP_TXT = os.path.join(PROJ, "classpath.txt")

JDK = r"C:\Program Files\Zulu\zulu-21\bin"
JAVAC = os.path.join(JDK, "javac.exe")
JAR = os.path.join(JDK, "jar.exe")

# 编译目标：官方 NeoForge 21.1.268 的客户端 jar（官方名，和运行时一致）
META_LIBS = r"E:\新建文件夹\meta\libraries"
MC_SRG = os.path.join(META_LIBS, r"net\minecraft\client\1.21.1-20240808.144430\client-1.21.1-20240808.144430-srg.jar")
UNIVERSAL_268 = os.path.join(META_LIBS, r"net\neoforged\neoforge\21.1.268\neoforge-21.1.268-universal.jar")
# 旧的可选项：moddev 合并 jar（现在已被 Gradle 清掉，留着做兜底）
MERGED = r"E:\mcreator工作区\zomboid\build\moddev\artifacts\neoforge-21.1.65-minecraft-merged.jar"
MODDEV_CP = r"E:\mcreator工作区\zomboid\build\moddev\clientLegacyClasspath.txt"


def _find_jar(base, suffix):
    if not os.path.isdir(base):
        return None
    for root, _, files in os.walk(base):
        for f in files:
            if f.endswith(suffix):
                return os.path.join(root, f)
    return None


def find_universal():
    return UNIVERSAL_268 if os.path.exists(UNIVERSAL_268) else _find_jar(
        r"C:\Users\bread\.gradle\caches\modules-2\files-2.1\net.neoforged\neoforge", "-universal.jar")


def find_annotations():
    return _find_jar(r"C:\Users\bread\.gradle\caches\modules-2\files-2.1\org.jetbrains\annotations", ".jar")


def build_classpath():
    """编译期 classpath：客户端 srg jar（含全部 MC 类）+ NeoForge universal + 依赖库。"""
    parts = []
    if os.path.exists(MERGED):
        parts.append(MERGED)
    if os.path.exists(MC_SRG):
        parts.append(MC_SRG)
    u = find_universal()
    if u:
        parts.append(u)
    a = find_annotations()
    if a:
        parts.append(a)

    # 把 meta/libraries 下所有 jar 都挂上（含 gson/asm/datafixerupper 等）
    if os.path.isdir(META_LIBS):
        for root, _, files in os.walk(META_LIBS):
            for f in files:
                if f.endswith(".jar"):
                    p = os.path.join(root, f)
                    if p not in parts:
                        parts.append(p)

    # 兜底：moddev 的 legacy classpath（路径含中文，Python 侧要能读）
    if os.path.exists(MODDEV_CP):
        try:
            with open(MODDEV_CP, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and os.path.exists(line) and line not in parts:
                        parts.append(line)
        except Exception as e:
            print("warn: cannot read moddev classpath:", e)

    # 可选依赖：Jade（准星看生长状态）。编译要它的 API；
    # 运行时没装 Jade 也不会崩 —— JadePlugin 只靠 @WailaPlugin 注解被 Jade 反射发现，
    # 主类和其它类一律不 import 它。
    jade_paths = [
        r"E:\新建文件夹\profiles\末日农田0.0.4Alpha\mods\Jade-1.21.1-NeoForge-15.10.6.jar",
        r"E:\新建文件夹\profiles\1.21.1新模组测试\mods\Jade-1.21.1-NeoForge-15.10.6.jar",
    ]
    jade_found = None
    for jp in jade_paths:
        if os.path.exists(jp):
            jade_found = jp
            break
    if jade_found is None:
        prof = r"E:\新建文件夹\profiles"
        if os.path.isdir(prof):
            for d in os.listdir(prof):
                mods = os.path.join(prof, d, "mods")
                if not os.path.isdir(mods):
                    continue
                for f in os.listdir(mods):
                    if f.startswith("Jade-") and f.endswith(".jar"):
                        jade_found = os.path.join(mods, f)
                        break
                if jade_found:
                    break
    if jade_found:
        parts.append(jade_found)
        print("jade api:", os.path.basename(jade_found))
    else:
        print("WARN: 找不到 Jade jar，Jade 联动将无法编译")

    # 可选依赖：节气模组 EclipticSeasons（给草药配适宜季节）。
    # 运行时没装也不会崩：EclipticSeasonsCompat.init() 先检查 ModList，
    # 真正碰它 API 的 Listener 是独立静态内部类，未加载时不会被解析。
    es_paths = [
        r"E:\新建文件夹\profiles\末日农田0.0.4Alpha\mods\EclipticSeasons-1.21.1-neoforge-0.15.5.1.jar",
    ]
    es_found = None
    for ep in es_paths:
        if os.path.exists(ep):
            es_found = ep
            break
    if es_found is None:
        prof = r"E:\新建文件夹\profiles"
        if os.path.isdir(prof):
            for d in os.listdir(prof):
                mods = os.path.join(prof, d, "mods")
                if not os.path.isdir(mods):
                    continue
                for f in os.listdir(mods):
                    if f.startswith("EclipticSeasons-") and f.endswith(".jar"):
                        es_found = os.path.join(mods, f)
                        break
                if es_found:
                    break
    if es_found:
        parts.append(es_found)
        print("eclipticseasons api:", os.path.basename(es_found))
    else:
        print("WARN: 找不到 EclipticSeasons jar，节气联动将无法编译")

    # 去重、保序；只留真实存在的
    seen, out = set(), []
    for p in parts:
        key = os.path.normcase(p)
        if key in seen:
            continue
        if not os.path.exists(p):
            continue
        seen.add(key)
        out.append(p)
    return out


def sh(cmd):
    """跑子进程；stdout/stderr 统一按 UTF-8 解码，避免 GBK 控制台报 UnicodeEncodeError。"""
    printable = " ".join(cmd) if isinstance(cmd, list) else cmd
    print(">", printable[:300])
    r = subprocess.run(
        cmd, cwd=PROJ, capture_output=True,
        text=True, encoding="utf-8", errors="replace",
    )
    for stream in (r.stdout, r.stderr):
        if stream and stream.strip():
            # 只回显前 4000 字符，别把 classpath 刷满屏
            print(stream[:4000])
    return r.returncode


def main():
    cp = build_classpath()
    with open(CP_TXT, "w", encoding="utf-8") as f:
        f.write(";".join(cp))
    print("classpath entries:", len(cp))

    if os.path.isdir(CLASSES):
        shutil.rmtree(CLASSES, ignore_errors=True)
    os.makedirs(CLASSES, exist_ok=True)
    os.makedirs(LIBOUT, exist_ok=True)

    srcs = []
    for root, _, files in os.walk(os.path.join(PROJ, "src", "main", "java")):
        for f in files:
            if f.endswith(".java"):
                srcs.append(os.path.join(root, f))

    # classpath 拼起来远超 Windows 命令行上限，走 javac 的 @argfile。
    # argfile 里反斜杠是转义符，路径一律换成正斜杠。
    def fwd(p):
        return p.replace("\\", "/")

    argfile = os.path.join(BUILD, "javac.args")
    with open(argfile, "w", encoding="utf-8") as f:
        f.write('-encoding UTF-8\n')
        f.write('-proc:none\n')
        f.write('-nowarn\n')
        f.write('-d "%s"\n' % fwd(CLASSES))
        f.write('-classpath "%s"\n' % ";".join(fwd(x) for x in cp))
        for s in srcs:
            f.write('"%s"\n' % fwd(s))

    rc = sh([JAVAC, "@" + argfile])
    if rc != 0:
        print("COMPILE FAILED")
        return rc

    # 复制资源
    for root, _, files in os.walk(os.path.join(PROJ, "src", "main", "resources")):
        for f in files:
            s = os.path.join(root, f)
            rel = os.path.relpath(s, os.path.join(PROJ, "src", "main", "resources"))
            d = os.path.join(CLASSES, rel)
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copyfile(s, d)

    # 许可证与素材来源清单：放在项目根，单独拷进 jar 根目录。
    # 发布要求（AFL-3.0 需保留署名与原许可声明），别漏。
    for legal in ("LICENSE", "NOTICE.md", "README.md"):
        src_legal = os.path.join(PROJ, legal)
        if os.path.exists(src_legal):
            shutil.copyfile(src_legal, os.path.join(CLASSES, legal))
            print("bundled:", legal)
        elif legal == "LICENSE":
            print("WARN: LICENSE 缺失！发布前必须补上")

    jar_path = os.path.join(LIBOUT, "meds_and_herbs_farming-1.0.0.jar")
    if os.path.exists(jar_path):
        os.remove(jar_path)

    rc = sh([JAR, "--create", "--file", jar_path, "-C", CLASSES, "."])
    if rc != 0:
        print("JAR FAILED")
        return rc

    print("OK:", jar_path, os.path.getsize(jar_path), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
