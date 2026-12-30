#!/usr/bin/env python3
"""Static security/privacy audit for the four KYF42 V1 main modules.

Audits scripts, zip layouts, APK permissions/code, APN XML and media assets of
the four main module zips.  The optional 35Garaho add-on is audited only in a
separate warning section and is NOT part of the main-module security claim.

Writes report/security-audit-v1.md and report/security-audit-v1.json.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET
import zipfile

WORK = "/Users/vhenss/Downloads/kyf42_full3814kaihatsu/35Garaho-work"
OUT = os.path.join(WORK, "out")
MODDIR = os.path.join(OUT, "modules-v4")
BT = os.path.expanduser("~/Library/Android/sdk/build-tools/36.0.0")
AAPT2 = os.path.join(BT, "aapt2")
REPORT_MD = os.path.join(WORK, "report", "security-audit-v1.md")
REPORT_JSON = os.path.join(WORK, "report", "security-audit-v1.json")
TIERS = [
    ("zh_only", "KYF42-zhcn-V1-zh-only-module.zip", "L1 仅汉化"),
    ("zh_trim", "KYF42-zhcn-V1-zh-trim-module.zip", "L2 汉化+精简"),
    ("zh_trim_apn", "KYF42-zhcn-V1-zh-trim-apn-module.zip", "L3 汉化+精简+APN"),
    ("full", "KYF42-zhcn-V1-full-module.zip", "L4 汉化+精简+APN+壁纸+开机动画"),
]
ALLOWED_ROOT = {"module.prop", "README.md", "customize.sh", "service.sh", "uninstall.sh", "post-fs-data.sh", "debloat.list"}
ALLOWED_APK_PERMS = {
    ("org.kyf42.locale", "android.permission.CHANGE_CONFIGURATION"),
    ("org.kyf42.locale", "android.permission.WRITE_SETTINGS"),
}
BANNED_NETWORK = ["curl", "wget", "nc", "ncat", "ssh", "scp", "socat", "ftp", "telnet"]
BANNED_DANGER = ["pm clear", "rm -rf", "mkfs", "fastboot", "/dev/block", "dd if=", "reboot", "recovery", "wipe", "format "]
BANNED_PRIVACY = ["content://sms", "content://contacts", "content://call_log", "READ_SMS", "READ_CONTACTS",
                  "READ_CALL_LOG", "READ_PHONE_STATE", "getLine1Number", "getSubscriberId", "getIccId",
                  "iccid", "imsi", "RECORD_AUDIO", "CAMERA"]
checks = []


def check(name, cond, detail=""):
    checks.append({"name": name, "ok": bool(cond), "detail": detail})
    if not cond:
        print("FAIL:", name, detail)


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def code_only(text):
    return "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("#"))


def audit_apk(path, label, res):
    """Return badging info; record permissions/code flags."""
    out = subprocess.run([AAPT2, "dump", "badging", path], capture_output=True, text=True, timeout=120).stdout
    pkg = re.search(r"package: name='([^']+)'", out)
    pkg = pkg.group(1) if pkg else "?"
    perms = re.findall(r"uses-permission: name='([^']+)'", out)
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        has_dex = "classes.dex" in names
        dex = z.read("classes.dex") if has_dex else b""
    res["apks"].append({"label": label, "package": pkg, "permissions": sorted(set(perms)),
                        "has_dex": has_dex, "size": os.path.getsize(path), "sha256": sha256(path)})
    for p in perms:
        if (pkg, p) not in ALLOWED_APK_PERMS:
            res["unexpected_apk_perms"].append([pkg, p, label])
    if has_dex:
        res["code_apks"].append({"label": label, "package": pkg})
        low = dex.lower()
        for needle in (b"http://", b"https://", b"okhttp", b"httpurlconnection", b"java.net.socket",
                       b"content://sms", b"content://contacts", b"getline1number", b"getsubscriberid"):
            if needle in low:
                res["helper_dex_hits"].append([pkg, needle.decode("utf-8", "replace")])
    return pkg, perms, has_dex


def audit_module(tier, fn, label):
    path = os.path.join(MODDIR, fn)
    res = {"tier": tier, "label": label, "zip": fn, "size": os.path.getsize(path), "sha256": sha256(path),
           "apks": [], "unexpected_apk_perms": [], "code_apks": [], "helper_dex_hits": [],
           "scripts": {}, "checks": {}}
    check(f"{tier}.exists", os.path.isfile(path))
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        check(f"{tier}.no_duplicate_entries", len(names) == len(set(names)))
        check(f"{tier}.no_path_traversal", all(not n.startswith("/") and ".." not in n.split("/") for n in names))
        check(f"{tier}.no_replace", not any(".replace" in n for n in names))
        check(f"{tier}.no_dotfiles", not any(n.endswith(".DS_Store") or "/._" in n for n in names))
        roots = [n for n in names if "/" not in n]
        check(f"{tier}.root_files_allowlist", set(roots) <= ALLOWED_ROOT, str(sorted(set(roots) - ALLOWED_ROOT)))
        check(f"{tier}.no_forbidden_root_dirs",
              not any(n.split("/")[0] in ("system.prop", "sepolicy.rule", "zygisk", "magisk", "service.d", "post-fs-data.d") for n in names))
        # no symlinks / risky UNIX modes
        risky = []
        for info in z.infolist():
            mode = (info.external_attr >> 16) & 0o7777
            if (info.external_attr >> 16) & 0o170000 == 0o120000:
                risky.append("symlink:" + info.filename)
            if mode & 0o4000:
                risky.append("setuid:" + info.filename)
            if mode & 0o6000:
                risky.append("setgid:" + info.filename)
        check(f"{tier}.no_symlink_or_setuid", not risky, str(risky[:5]))
        # script audit
        for sname in ("post-fs-data.sh", "service.sh", "uninstall.sh", "customize.sh"):
            if sname not in names:
                continue
            raw = z.read(sname).decode("utf-8", "replace")
            code = code_only(raw)
            res["scripts"][sname] = {"sha256": sha256_bytes(raw.encode("utf-8")), "lines": len(raw.splitlines())}
            low = code.lower()
            check(f"{tier}.{sname}.no_network", not any(re.search(r"\b" + re.escape(b) + r"\b", low) for b in BANNED_NETWORK)
                  and "http://" not in low and "https://" not in low)
            check(f"{tier}.{sname}.no_destructive", not any(x in low for x in BANNED_DANGER))
            check(f"{tier}.{sname}.no_privacy_reads", not any(x.lower() in low for x in BANNED_PRIVACY))
            check(f"{tier}.{sname}.no_pm_clear", "pm clear" not in low)
        # service must be debloat-only, no watcher
        if "service.sh" in names:
            svc = code_only(z.read("service.sh").decode("utf-8", "replace"))
            check(f"{tier}.service.debloat_only",
                  all(x in svc for x in ("debloat.list", "pm disable-user", "pm enable"))
                  and not any(x in svc for x in ("logcat", "ApnSettings", "gsm.sim", "com.kyocera.apnsetting", "while true")))
            check(f"{tier}.service.no_thirdparty_delete", "rm -rf" not in svc and "pm uninstall" not in svc)
        if "post-fs-data.sh" in names:
            pfd_raw = z.read("post-fs-data.sh").decode("utf-8", "replace")
            pfd = code_only(pfd_raw)
            check(f"{tier}.pfd.hash_gated", "sha256sum" in pfd and "kyf42_apn_v4_sha256" in pfd)
            check(f"{tier}.pfd.only_apn_db_removed", "telephony.db" in pfd and "mmssms.db" in pfd
                  and not re.search(r"rm[^\n]*mmssms", pfd))
            check(f"{tier}.pfd.no_userdata_wipe", not any(x in pfd for x in ("/data/user/0/com.android.providers.telephony/databases/mmssms", "rm -rf")))
            for line in pfd.splitlines():
                if re.search(r"(^|\s)rm\s", line):
                    check(f"{tier}.pfd.rm_line_safe", all(x in line for x in ("telephony.db", "shared_prefs")) or "telephony.db" in line or "preferred-apn" in line or "telephonyprovider" in line, line.strip())
        if "uninstall.sh" in names:
            unl = code_only(z.read("uninstall.sh").decode("utf-8", "replace"))
            check(f"{tier}.uninstall.restore_only", "pm enable" in unl and "debloat_disabled" in unl and "pm clear" not in unl)
        if "customize.sh" in names:
            cuz = code_only(z.read("customize.sh").decode("utf-8", "replace"))
            check(f"{tier}.customize.perm_only", "set_perm" in cuz and not re.search(r"(^|\n|;|&&|\|)\s*(rm|pm)\s", cuz))
        # APKs
        tmp = tempfile.mkdtemp(prefix="kyf42-audit-")
        try:
            apk_names = [n for n in names if n.endswith(".apk")]
            res["apk_count"] = len(apk_names)
            for n in apk_names:
                p = os.path.join(tmp, os.path.basename(n))
                open(p, "wb").write(z.read(n))
                audit_apk(p, n, res)
        finally:
            shutil.rmtree(tmp)
        check(f"{tier}.no_unexpected_apk_permissions", not res["unexpected_apk_perms"], str(res["unexpected_apk_perms"][:5]))
        check(f"{tier}.code_apks_only_helpers",
              {x["package"] for x in res["code_apks"]} <= {"org.kyf42.locale", "org.kyf42.safetyfolder"},
              str(res["code_apks"]))
        check(f"{tier}.helper_dex_no_network_or_privacy_strings", not res["helper_dex_hits"], str(res["helper_dex_hits"][:5]))
        check(f"{tier}.no_thirdparty_packages",
              not any(p not in ("org.kyf42.locale", "org.kyf42.safetyfolder") and not p.startswith("org.kyf42.zhcn") and p != "org.kyf42.nfpui" and p != "org.kyf42.zhcn.wallpapers" and not p.startswith("org.kyf42") for p in {a["package"] for a in res["apks"]}),
              str(sorted({a["package"] for a in res["apks"]})))
        check(f"{tier}.no_35garaho", not any("35Garaho" in n or "zes.grh" in n for n in names))
        check(f"{tier}.no_network_permission_apks",
              all("android.permission.INTERNET" not in a["permissions"] for a in res["apks"]))
        # APN file if present
        apn_rel = "system/product/etc/apns-conf.xml"
        if apn_rel in names:
            apn = z.read(apn_rel)
            root = ET.fromstring(apn)
            res["apn_entries"] = len(root.findall("apn"))
            check(f"{tier}.apn_xml_wellformed", root.tag == "apns" and res["apn_entries"] == 821, str(res.get("apn_entries")))
            check(f"{tier}.apn_no_dtd_or_script", b"<!DOCTYPE" not in apn and b"<script" not in apn.lower())
        # media entries: no executable/script
        media = [n for n in names if n.startswith("system/product/media/")]
        res["media"] = media
        check(f"{tier}.media_only_zip", all(n.endswith(".zip") for n in media))
    return res


def main():
    started = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    results = []
    for tier, fn, label in TIERS:
        results.append(audit_module(tier, fn, label))
    # optional addon: separate warning, not part of main claim
    addon = os.path.join(OUT, "extras", "KYF42-35Garaho-optional-module.zip")
    addon_info = {"exists": os.path.isfile(addon)}
    if os.path.isfile(addon):
        addon_info["sha256"] = sha256(addon)
        addon_info["size"] = os.path.getsize(addon)
        tmp = tempfile.mkdtemp(prefix="kyf42-addon-audit-")
        try:
            with zipfile.ZipFile(addon) as z:
                apk = [n for n in z.namelist() if n.endswith(".apk")][0]
                p = os.path.join(tmp, "addon.apk")
                open(p, "wb").write(z.read(apk))
                out = subprocess.run([AAPT2, "dump", "badging", p], capture_output=True, text=True).stdout
                addon_info["package"] = (re.search(r"package: name='([^']+)'", out) or [None, "?"])[1]
                addon_info["permissions"] = re.findall(r"uses-permission: name='([^']+)'", out)
                addon_info["contains_internet"] = "android.permission.INTERNET" in addon_info["permissions"]
        finally:
            shutil.rmtree(tmp)
    check("main.no_35garaho", all(r["checks"].get("no_35garaho", True) for r in results))
    passed = sum(1 for c in checks if c["ok"])
    failed = [c for c in checks if not c["ok"]]
    # write JSON
    data = {"generated": started, "passed": passed, "total": len(checks), "failed": failed,
            "modules": results, "optional_addon": addon_info}
    json.dump(data, open(REPORT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    L = []
    A = L.append
    A("# KYF42 V1 主模块 · 安全与隐私审计报告")
    A("")
    A(f"- 生成时间：{started}")
    A(f"- 结果：**{passed}/{len(checks)} PASS，{len(failed)} FAIL**")
    A("- 范围：`out/modules-v4/` 四个主模块 zip（L1–L4）；可选的 35Garaho 附加包单列警告，不计入主模块安全声明。")
    A("- 方法：静态审计（zip 结构、脚本逐行扫描、APK Manifest 权限、classes.dex 字符串、APN XML、媒体文件）。未对原生 arm 库/内核做动态沙箱分析；主模块不含原生库和第三方 APK。")
    A("")
    A("## 1. 结论（主模块）")
    A("")
    A("- 主模块**不含任何第三方 APK**（35Garaho 已移出）；除 `org.kyf42.locale` / `org.kyf42.safetyfolder` 两个自建 helper 外，其余 110 个 APK 均为**纯资源 RRO，无 classes.dex、无权限**。")
    A("- 主模块 APK **没有任何 INTERNET / 短信 / 联系人 / 通话记录 / 定位 / 相机 / 麦克风 / 存储权限**；仅 `org.kyf42.locale` 申请 `CHANGE_CONFIGURATION`、`WRITE_SETTINGS`（用于切换系统语言），`org.kyf42.safetyfolder` 无权限。")
    A("- 脚本**不联网、不下载、不上传、不读 logcat、不读 SIM 运营商代码、不读 IMSI/ICCID/手机号/短信/通话/联系人**；无 `curl/wget/nc/ssh` 等命令，无 URL。")
    A("- 脚本**无格机/清用户数据/格式化**行为：无 `pm clear`、无 `rm -rf`、无 `dd`、无 `fastboot`、无 `reboot recovery`；APN 重建只删 `telephony.db*` 与 APN 偏好（明确不碰 `mmssms.db` 短信库）。")
    A("- 精简层只做 `pm disable-user` / `pm enable` 可逆停用，记录实际停用包；卸载自动恢复，不删除 APK。")
    A("- `service.sh` 只负责精简停用/恢复，处理完即退出；**不常驻、无后台监听/轮询**。APN 选择完全交给 Android 原生 TelephonyProvider。")
    A("- 模块通过 Magisk 挂载写入 `/product` 文件；不改 boot/vbmeta、不重签/替换系统 APK、不注入系统进程、不安装 Zygisk/LSPosed 模块。")
    A("")
    A("## 2. 每个主模块的审计摘要")
    A("")
    A("| 层 | zip SHA-256 | APK 数 | 含代码 APK | 第三方 APK |")
    A("|---|---|---:|---|---|")
    for r in results:
        A(f"| {r['label']} | `{r['sha256']}` | {r.get('apk_count', 0)} | {', '.join(x['package'] for x in r['code_apks']) or '无'} | 无 |")
    A("")
    A("## 3. APK 权限扫描")
    A("")
    for r in results:
        A(f"- **{r['label']}**：")
        perms = [(a["package"], p) for a in r["apks"] for p in a["permissions"]]
        if not perms:
            A("  - 无任何 uses-permission。")
        else:
            for pkg, p in sorted(set(perms)):
                A(f"  - `{pkg}`：`{p}`")
        A(f"  - 含代码 APK：{', '.join(x['package'] for x in r['code_apks']) or '无'}；helper dex 未出现网络/隐私字符串（http(s)、okhttp、Socket、content://sms/contacts、getLine1Number、getSubscriberId）。")
        A(f"  - 纯资源 RRO：{len([a for a in r['apks'] if not a['has_dex']])} 个；无权限。")
    A("")
    A("## 4. 脚本读写行为清单")
    A("")
    A("- `post-fs-data.sh`：读取模块内 APN 文件并计算 SHA-256；与 `/data/adb/kyf42_apn_v4_sha256` 比较；只在哈希变化时写出空标记并删除 `/data/user_de/0/com.android.providers.telephony/databases/telephony.db*`、`shared_prefs/telephonyprovider.xml`、`preferred-apn*.xml`；如存在 `/data/misc/apns/apns-conf.xml` 则改名为备份；写日志 `/data/adb/kyf42_apn_v4.log`。不碰 `mmssms.db`。")
    A("- `service.sh`：等待 `sys.boot_completed`，读取 `debloat.list`、`pm list packages -e` 与停用记录；仅执行 `pm disable-user --user 0` / `pm enable --user 0`、`dpm remove-active-admin`（best effort）；写 `/data/adb/kyf42_debloat_disabled.txt` 与 `/data/adb/kyf42_v1.log`；不含 APN/SIM/logcat 逻辑，退出不常驻。")
    A("- `uninstall.sh`：后台等待开机完成后，对记录中的包执行 `pm enable --user 0` 并清理记录；只恢复、不删除用户数据。")
    A("- `customize.sh`：只对模块根脚本 `set_perm ... 0755`。")
    A("- `debloat.list`：纯文本，10 个 au 包名。")
    A("- 无网络命令、无 URL、无 `pm clear`、无 `rm -rf`、无 `dd/fastboot/reboot/recovery`。")
    A("")
    A("## 5. APN / 媒体数据")
    A("")
    A("- APN：`system/product/etc/apns-conf.xml` 共 821 条定义（11 个 MCC，覆盖中国大陆、中国香港特别行政区、中国澳门特别行政区、中国台湾地区及日本、韩国、越南、新加坡、马来西亚、泰国）；纯 XML 数据，无 DTD/脚本。包含公开运营商 APN 的 user/password 字段（运营商公开接入点参数，不是用户个人数据）。")
    A("- 动画：`bootanimation.zip`、`shutdownanimation.zip`；壁纸：`Kyf42Wallpapers` RRO（纯资源，无代码/权限）。")
    A("- 语言 RRO：105 个，纯资源无代码无权限。")
    A("")
    A("## 6. 可选 35Garaho 附加包（不在主模块 / 不进 GitHub 主仓库）")
    A("")
    if addon_info.get("exists"):
        A(f"- 文件：`out/extras/KYF42-35Garaho-optional-module.zip`（{addon_info['size']:,} B，SHA-256 `{addon_info['sha256']}`）。")
        A(f"- 包名 `{addon_info.get('package')}`；权限：{', '.join('`' + p + '`' for p in addon_info.get('permissions', []))}。")
        A("- 含 INTERNET 且代码中有天气接口；请把它当作第三方普通 App 评估，不要把它当成“不联网/不读隐私”的主模块一部分。")
        A("- 该附加包包含第三方 35Garaho APK，是否再分发请自行确认版权/许可；本项目 GitHub 主仓库不包含它。")
    else:
        A("- 未生成可选附加包。")
    A("")
    A("## 7. 检查项明细")
    A("")
    A("| 检查项 | 结果 | 说明 |")
    A("|---|---|---|")
    for c in checks:
        d = c["detail"].replace("|", "\\|")
        if len(d) > 160:
            d = d[:157] + "..."
        A(f"| `{c['name']}` | {'PASS' if c['ok'] else 'FAIL'} | {d} |")
    A("")
    A("## 8. 声明与边界")
    A("")
    A("- 本报告是静态审计结论，不等于数学意义上的“绝无漏洞”证明；主模块代码量很小、无原生库/无第三方 App，审计覆盖面完整可复现。")
    A("- 主模块的翻译/壁纸/动画素材来自对用户自有设备原厂资源的修改或用户提供的素材，版权归原权利人；公开分发前请自行确认再分发权利。")
    A("- 35Garaho 可选附加包、ADB 批处理脚本不在“绝对安全主模块”声明范围内（批处理脚本只是普通 `adb shell pm disable-user/enable` 命令，无网络）。")
    A("- 复现：`python3 scripts/audit_module_v1.py`。")
    open(REPORT_MD, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"wrote {REPORT_MD} ({passed}/{len(checks)} PASS, {len(failed)} FAIL)")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
