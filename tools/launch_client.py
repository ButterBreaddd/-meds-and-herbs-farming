# -*- coding: utf-8 -*-
"""用真实 NeoForge 21.1.268 客户端运行时加载 mod，验证注册表/资源没问题。

完全照官方 version json 复刻启动参数：
  - module path 只放官方列的那几个 jar；
  - 其余全走 classpath；
  - launchTarget=forgeclient，natives 指向本机解包目录。
游戏起来后会跑完 mod 构造、注册、资源加载；我们再从日志里找 mod 相关的报错。
"""
import json
import os
import subprocess
import sys
import time

META = r"E:\新建文件夹\meta"
VER = os.path.join(META, "versions", "1.21.1-21.1.268", "1.21.1-21.1.268.json")
LIBS = os.path.join(META, "libraries")
ASSETS = os.path.join(META, "assets")
NATIVES = os.path.join(META, "natives", "1.21.1-21.1.268", "windows")

PROJ = r"E:\文档\deepseek-harness\default-workspace\meds_and_herbs_farming"
WORK = os.path.join(PROJ, "build", "testgame")
JAVA = r"C:\Program Files\Zulu\zulu-21\bin\java.exe"

MODULE_JAR_PATHS = [
    r"cpw\mods\bootstraplauncher\2.0.2\bootstraplauncher-2.0.2.jar",
    r"cpw\mods\securejarhandler\3.0.8\securejarhandler-3.0.8.jar",
    r"org\ow2\asm\asm-commons\9.10.1\asm-commons-9.10.1.jar",
    r"org\ow2\asm\asm-util\9.10.1\asm-util-9.10.1.jar",
    r"org\ow2\asm\asm-analysis\9.10.1\asm-analysis-9.10.1.jar",
    r"org\ow2\asm\asm-tree\9.10.1\asm-tree-9.10.1.jar",
    r"org\ow2\asm\asm\9.10.1\asm-9.10.1.jar",
    r"net\neoforged\JarJarFileSystems\0.4.1\JarJarFileSystems-0.4.1.jar",
]


def lib_path(lib):
    art = (lib.get("downloads") or {}).get("artifact") or {}
    p = art.get("path")
    if p:
        return os.path.join(LIBS, p.replace("/", os.sep))
    parts = lib["name"].split(":")
    if len(parts) < 3:
        return None
    g, a, v = parts[0], parts[1], parts[2]
    cand = os.path.join(LIBS, g.replace(".", os.sep), a, v, "%s-%s.jar" % (a, v))
    return cand if os.path.exists(cand) else None


def windows_allowed(lib):
    rules = lib.get("rules")
    if not rules:
        return True
    allow = False
    for r in rules:
        os_name = (r.get("os") or {}).get("name")
        arch = (r.get("os") or {}).get("arch")
        if r["action"] == "allow" and (os_name is None or os_name == "windows"):
            if arch is None or arch == "x86_64":
                allow = True
        if r["action"] == "disallow" and os_name == "windows":
            allow = False
    return allow


def artifact_key(path):
    import re
    base = os.path.basename(path)
    if base.endswith(".jar"):
        base = base[:-4]
    m = re.match(r"^(.*?)-\d[^-]*$", base)
    return (m.group(1) if m else base).lower()


def main():
    j = json.load(open(VER, encoding="utf-8"))
    cp = []
    for lib in j["libraries"]:
        if not windows_allowed(lib):
            continue
        p = lib_path(lib)
        if p and os.path.exists(p):
            cp.append(p)

    mpath_entries = [os.path.join(LIBS, p) for p in MODULE_JAR_PATHS]
    missing = [p for p in mpath_entries if not os.path.exists(p)]
    if missing:
        print("!! missing module jars:", missing)
        return 1
    mset = set(os.path.normcase(os.path.abspath(p)) for p in mpath_entries)
    mkeys = set(artifact_key(p) for p in mpath_entries)
    cp = [p for p in cp
          if os.path.normcase(os.path.abspath(p)) not in mset and artifact_key(p) not in mkeys]
    # neoforge universal jar 必须在 classpath 上，FML 靠它注册 neoforge 这个 mod 本体
    nf = os.path.join(LIBS, "net", "neoforged", "neoforge", "21.1.268", "neoforge-21.1.268-universal.jar")
    cp = [p for p in cp if os.path.normcase(os.path.abspath(p)) != os.path.normcase(os.path.abspath(nf))]
    if nf not in cp:
        cp.append(nf)
    # 客户端也要 minecraft client srg jar
    # client srg jar 已经嵌在 universal jar 里，单独挂会 split package，这里不再添加

    legacy = os.path.join(WORK, "legacy.txt")
    os.makedirs(WORK, exist_ok=True)
    with open(legacy, "w", encoding="utf-8") as f:
        f.write(chr(10).join(cp))

    mpath = ";".join(mpath_entries)
    cps = ";".join(cp)
    print("module path %d, classpath %d" % (len(mpath_entries), len(cp)))

    args = [
        "-p", mpath,
        "--add-modules", "ALL-MODULE-PATH",
        "--add-opens", "java.base/java.util.jar=cpw.mods.securejarhandler",
        "--add-opens", "java.base/java.lang.invoke=cpw.mods.securejarhandler",
        "--add-exports", "java.base/sun.security.util=cpw.mods.securejarhandler",
        "--add-exports", "jdk.naming.dns/com.sun.jndi.dns=java.naming",
        "-Djava.library.path=" + NATIVES,
        "-Djna.tmpdir=" + NATIVES,
        "-Dorg.lwjgl.system.SharedLibraryExtractPath=" + NATIVES,
        "-Dio.netty.native.workdir=" + NATIVES,
        "-Dminecraft.launcher.brand=dsh-test",
        "-Dminecraft.launcher.version=1.0",
        "-Dlog4j2.configurationFile=" + os.path.join(WORK, "clientLog4j2.xml"),
        "-DlegacyClassPath.file=" + legacy,
        "-DignoreList=client-extra",
        "-DlibraryDirectory=" + LIBS,
        "-Djava.net.preferIPv6Addresses=system",
        "-cp", cps,
        "cpw.mods.bootstraplauncher.BootstrapLauncher",
        "--username", "TestPlayer",
        "--version", "1.21.1",
        "--gameDir", WORK,
        "--assetsDir", ASSETS,
        "--assetIndex", "17",
        "--uuid", "00000000000000000000000000000001",
        "--accessToken", "0",
        "--userType", "legacy",
        "--versionType", "release",
        "--fml.neoForgeVersion", "21.1.268",
        "--fml.fmlVersion", "4.0.45",
        "--fml.mcVersion", "1.21.1",
        "--fml.neoFormVersion", "20240808.144430",
        "--launchTarget", "forgeclient",
    ]

    out = open(os.path.join(WORK, "out.log"), "w", encoding="utf-8", errors="replace")
    err = open(os.path.join(WORK, "err.log"), "w", encoding="utf-8", errors="replace")
    p = subprocess.Popen([JAVA] + args, cwd=WORK, stdout=out, stderr=err)
    deadline = time.time() + 180
    while time.time() < deadline and p.poll() is None:
        time.sleep(1)
    still = p.poll() is None
    if still:
        print("client still running after 180s -> killing")
        p.kill()
        try:
            p.wait(timeout=20)
        except Exception:
            pass
    out.close()
    err.close()

    log = open(os.path.join(WORK, "out.log"), encoding="utf-8", errors="replace").read()
    elog = open(os.path.join(WORK, "err.log"), encoding="utf-8", errors="replace").read()
    print("exit:", None if still else p.returncode)
    if elog.strip():
        print("\n=== stderr ===")
        print(elog[:2500])
    for kw in ["meds_and_herbs_farming", "meds_and_herbs", "Done (", "ERROR", "Exception",
               "Caused by", "Mod loading"]:
        hits = [ln for ln in log.splitlines() if kw in ln]
        print("\n--- %s (%d) ---" % (kw, len(hits)))
        for ln in hits[:12]:
            print("   ", ln.strip()[:220])
    return 0


if __name__ == "__main__":
    sys.exit(main())
