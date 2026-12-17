# -*- coding: utf-8 -*-
"""用真实 NeoForge 21.1.268 运行时启动专用服务端，验证 mod 能正常加载。

不依赖 Gradle，完全照官方 version json 的启动参数复刻：
  - module path 只放 7 个 jar（bootstraplauncher / securejarhandler / asm x5 / JarJarFileSystems）；
  - 其余全部走 classpath；
  - BootstrapLauncher + forgeserveruserdev 拉起服务端。
这样运行环境和玩家真机一致，能真实暴露 mod 的注册/资源错误。
"""
import json
import os
import subprocess
import sys
import time
import zipfile

META = r"E:\新建文件夹\meta"
VER = os.path.join(META, "versions", "1.21.1-21.1.268", "1.21.1-21.1.268.json")
LIBS = os.path.join(META, "libraries")
PROJ = r"E:\文档\deepseek-harness\default-workspace\meds_and_herbs_farming"
WORK = os.path.join(PROJ, "build", "testserver")
JAVA = r"C:\Program Files\Zulu\zulu-21\bin\java.exe"

# 官方 -p 里列的那 7 个（相对 libraries 的路径）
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
        if r["action"] == "allow" and (os_name is None or os_name == "windows"):
            allow = True
        if r["action"] == "disallow" and os_name == "windows":
            allow = False
    return allow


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
        print("!! 缺少 module jar:", missing)
        return 1
    module_set = set(os.path.normcase(os.path.abspath(p)) for p in mpath_entries)
    cp = [p for p in cp if os.path.normcase(os.path.abspath(p)) not in module_set]

    # 第三方库里的 asm 9.3 / gson 2.8.9 之类老版本会跟 module path 上的抢包，剔掉
    def artifact_key(path):
        base = os.path.basename(path)
        if base.endswith(".jar"):
            base = base[:-4]
        import re
        m = re.match(r"^(.*?)-\d[^-]*$", base)
        return (m.group(1) if m else base).lower()

    mod_keys = set(artifact_key(p) for p in mpath_entries)
    cp = [p for p in cp if artifact_key(p) not in mod_keys]

    legacy = os.path.join(WORK, "legacy.txt")
    with open(legacy, "w", encoding="utf-8") as f:
        f.write(chr(10).join(cp))

    mpath = ";".join(mpath_entries)
    cps = ";".join(cp)
    print("module path: %d jars, classpath: %d jars" % (len(mpath_entries), len(cp)))

    args = [
        "-p", mpath,
        "--add-modules", "ALL-MODULE-PATH",
        "--add-opens", "java.base/java.util.jar=cpw.mods.securejarhandler",
        "--add-opens", "java.base/java.lang.invoke=cpw.mods.securejarhandler",
        "--add-exports", "java.base/sun.security.util=cpw.mods.securejarhandler",
        "--add-exports", "jdk.naming.dns/com.sun.jndi.dns=java.naming",
        "-Dlog4j2.configurationFile=" + os.path.join(WORK, "serverLog4j2.xml"),
        "-DlegacyClassPath.file=" + legacy,
        "-DignoreList=client-extra,neoforge-21.1.268.jar",
        "-DlibraryDirectory=" + LIBS,
        "-Djava.net.preferIPv6Addresses=system",
        "-cp", cps,
        "cpw.mods.bootstraplauncher.BootstrapLauncher",
        "--launchTarget", "forgeserveruserdev",
        "--gameDir", ".",
        "--fml.neoForgeVersion", "21.1.268",
        "--fml.fmlVersion", "4.0.45",
        "--fml.mcVersion", "1.21.1",
        "--fml.neoFormVersion", "20240808.144430",
    ]

    with open(os.path.join(WORK, "out.log"), "w", encoding="utf-8", errors="replace") as out, \
            open(os.path.join(WORK, "err.log"), "w", encoding="utf-8", errors="replace") as err:
        p = subprocess.Popen([JAVA] + args, cwd=WORK, stdout=out, stderr=err)
        deadline = time.time() + 240
        while time.time() < deadline and p.poll() is None:
            time.sleep(1)
        still = p.poll() is None
        if still:
            print("server still running after 240s -> killing")
            p.kill()
            try:
                p.wait(timeout=20)
            except Exception:
                pass

    log = open(os.path.join(WORK, "out.log"), encoding="utf-8", errors="replace").read()
    elog = open(os.path.join(WORK, "err.log"), encoding="utf-8", errors="replace").read()
    print("exit:", None if still else p.returncode)
    if elog.strip():
        print("\n=== stderr ===")
        print(elog[:3000])
    for kw in ["meds_and_herbs_farming", "meds_and_herbs", "Done (", "ERROR", "Exception", "Caused by"]:
        hits = [ln for ln in log.splitlines() if kw in ln]
        print("\n--- %s (%d) ---" % (kw, len(hits)))
        for ln in hits[:15]:
            print("   ", ln.strip()[:230])
    return 0


if __name__ == "__main__":
    sys.exit(main())
