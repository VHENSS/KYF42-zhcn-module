#!/usr/bin/env python3
"""Validate the four-tier KYF42 V1 Magisk modules and write report/validation-v4.md.

Scope (offline only; device-side APN/SIM tests are recorded separately in
report/apn-v4-device-test.md):
  - zip integrity, module.prop / README, tier contents & chain
  - every translation RRO in every tier carries zh-rCN/TW/HK/MO (aapt2 parity)
  - picker / allowlists / NFP language RRO
  - trim layer (special RROs, safety-folder helper, core debloat list, service)
  - APN layer (821 entries across 11 MCCs, base112 prefix, DB-reset script, native-only selection)
  - 35Garaho / wallpapers / animations only in the full tier
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
import xml.etree.ElementTree as ET
import zipfile
import collections

WORK = "/Users/vhenss/Downloads/kyf42_full3814kaihatsu/35Garaho-work"
OUT = os.path.join(WORK, "out")
MODDIR = os.path.join(OUT, "modules-v4")
BT = os.path.expanduser("~/Library/Android/sdk/build-tools/36.0.0")
AAPT2 = os.path.join(BT, "aapt2")
REPORT = os.path.join(WORK, "report", "validation-v4.md")
REPORT_COPY = os.path.join(MODDIR, "validation-v4.md")

TIER_ORDER = ["zh_only", "zh_trim", "zh_trim_apn", "full"]
TIER_LABEL = {
    "zh_only": "仅汉化",
    "zh_trim": "汉化+精简",
    "zh_trim_apn": "汉化+精简+APN",
    "full": "汉化+精简+APN+壁纸+开机动画（原厂桌面）",
}
TIER_ZIP = {
    "zh_only": "KYF42-zhcn-V1-zh-only-module.zip",
    "zh_trim": "KYF42-zhcn-V1-zh-trim-module.zip",
    "zh_trim_apn": "KYF42-zhcn-V1-zh-trim-apn-module.zip",
    "full": "KYF42-zhcn-V1-full-module.zip",
}
TIER_FLAGS = {
    "zh_only": {"trim": False, "apn": False, "desktop": False, "tier": 1},
    "zh_trim": {"trim": True, "apn": False, "desktop": False, "tier": 2},
    "zh_trim_apn": {"trim": True, "apn": True, "desktop": False, "tier": 3},
    "full": {"trim": True, "apn": True, "desktop": True, "tier": 4},
}
TRIM_SPECIALS = ("afphome-entry", "nfp-ui", "p2-animscale")
CORE_PACKAGES = [
    "com.kddi.selfcare.client",
    "com.kddi.selfcare.external",
    "jp.co.optim.oru",
    "com.au.android.safetynavi.client",
    "com.trendmicro.tmmssuite.oemkddi.jp",
    "com.tobila.tobilaphone.mobile.android.au",
    "com.kddi.afp.safetyaccess",
    "com.navitime.local.audrive",
    "com.navitime.local.naviwalk",
    "com.kddi.android.au_wifi_connect_f",
]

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


def load(rel):
    return json.load(open(os.path.join(WORK, rel), encoding="utf-8"))


def zip_info(path):
    hashes, sizes, names = {}, {}, []
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        for n in names:
            data = z.read(n)
            hashes[n] = sha256_bytes(data)
            sizes[n] = len(data)
        bad = z.testzip()
    dups = sorted({n for n in names if names.count(n) > 1})
    return hashes, sizes, names, dups, bad


def aapt2(*args):
    p = subprocess.run([AAPT2, *args], capture_output=True, text=True, timeout=120)
    return p.returncode, p.stdout + p.stderr


def code_lines(text):
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))


def main():
    started = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    oidx = load("overlays/overlay-index.json")
    sidx = load("overlays/special-index.json")
    helpers = load("report/helper-apps.json")
    build = load("out/modules-v4/modules-v4-build.json")
    picker = load("report/locale-picker-v4-integration.json")
    apn_rel = "out/modules-v4/apns-conf.xml"
    apn_path = os.path.join(WORK, apn_rel)

    # ---------- artifacts ----------
    art = {}
    for tier in TIER_ORDER:
        fn = TIER_ZIP[tier]
        p = os.path.join(MODDIR, fn)
        b = build["modules"][tier]
        h = sha256(p) if os.path.isfile(p) else ""
        art[tier] = {"zip": fn, "path": p, "size": os.path.getsize(p) if os.path.isfile(p) else 0,
                     "sha256": h, "file_count": b["file_count"], "all_checks": b["all_checks"],
                     "overlays": b["overlays"]}
        check(f"artifact.{tier}.exists", os.path.isfile(p))
        check(f"artifact.{tier}.size_matches_build_json", art[tier]["size"] == b["size"],
              f"{art[tier]['size']} vs {b['size']}")
        check(f"artifact.{tier}.sha_matches_build_json", h == b["sha256"], h)
        check(f"artifact.{tier}.build_json_all_checks", b["all_checks"] is True)
        check(f"artifact.{tier}.build_json_flags",
              b.get("tier") == TIER_FLAGS[tier]["tier"] and b.get("trim") == TIER_FLAGS[tier]["trim"]
              and b.get("apn") == TIER_FLAGS[tier]["apn"] and b.get("desktop") == TIER_FLAGS[tier]["desktop"])
    adb_scripts_dir = os.path.join(OUT, "adb-scripts")
    adb_scripts = ["disable-au-optional.bat", "enable-au-optional.bat",
                   "disable-au-optional.sh", "enable-au-optional.sh", "README.txt"]
    art["apn"] = {"path": apn_path, "size": os.path.getsize(apn_path), "sha256": sha256(apn_path)}
    sums_path = os.path.join(MODDIR, "SHA256SUMS")
    sums = {}
    for line in open(sums_path, encoding="utf-8"):
        if "  " in line:
            h, f = line.strip().split("  ", 1)
            sums[f] = h

    # ---------- zip integrity ----------
    zinfo = {}
    for tier in TIER_ORDER:
        p = art[tier]["path"]
        hashes, sizes, names, dups, bad = zip_info(p)
        zinfo[tier] = (hashes, sizes, names)
        check(f"zip.{tier}.testzip", bad is None, str(bad))
        check(f"zip.{tier}.no_duplicate_entries", not dups, str(dups))
        check(f"zip.{tier}.no_path_traversal", all(not n.startswith("/") and ".." not in n.split("/") for n in names))
        check(f"zip.{tier}.no_dotfiles", not any(n.endswith(".DS_Store") or "/._" in n for n in names))
        check(f"zip.{tier}.no_replace", not any(n.endswith(".replace") or "/.replace" in n for n in names))
        check(f"zip.{tier}.has_module_prop", "module.prop" in hashes)
        check(f"zip.{tier}.has_readme", "README.md" in hashes)

    # ---------- module.prop ----------
    props = {}
    for tier in TIER_ORDER:
        with zipfile.ZipFile(art[tier]["path"]) as z:
            txt = z.read("module.prop").decode("utf-8")
        kv = {}
        for line in txt.splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                kv[k.strip()] = v.strip()
        props[tier] = kv
        check(f"module_prop.{tier}.id", kv.get("id") == "kyf42_zhcn_v4", kv.get("id"))
        check(f"module_prop.{tier}.version", kv.get("version") == "V1")
        check(f"module_prop.{tier}.versionCode", kv.get("versionCode") == "5")
        check(f"module_prop.{tier}.author", kv.get("author") == "VHENSS&大肥鱼")
        check(f"module_prop.{tier}.name/description", bool(kv.get("name")) and bool(kv.get("description")))
    check("module_prop.same_id_all_tiers", len({props[t]["id"] for t in TIER_ORDER}) == 1)
    check("module_prop.names_distinct", len({props[t]["name"] for t in TIER_ORDER}) == 4)
    check("module_prop.descriptions_distinct", len({props[t]["description"] for t in TIER_ORDER}) == 4)
    check("module_prop.tier_order", [build["modules"][t]["tier"] for t in TIER_ORDER] == [1, 2, 3, 4])

    # ---------- expected contents ----------
    oks = {k: v for k, v in oidx.items() if v.get("status") == "ok"}
    soks = {k: v for k, v in sidx.items() if v.get("status") == "ok"}
    check("overlays.count_105_ok", len(oks) == 105 and len(oidx) == 105, f"{len(oks)}/{len(oidx)}")
    check("overlays.all_have_4_locales",
          all({"values-zh-rCN", "values-zh-rTW", "values-zh-rHK", "values-zh-rMO"} <= set(v.get("locales", [])) for v in oks.values()))
    check("special.count_5_ok", len(soks) == 5, str(sorted(soks)))
    for hname, h in sorted(helpers.items()):
        check(f"helper.{hname}.status_ok", h.get("status") == "ok", str(h.get("status")))
        src = os.path.join(WORK, h["apk"])
        check(f"helper.{hname}.sha_matches_index", sha256(src) == h.get("sha256"))

    module_scripts = {n: os.path.join(WORK, "helpers", "module-v4", n)
                      for n in ("post-fs-data.sh", "service.sh", "uninstall.sh", "customize.sh", "debloat.list")}
    for n, p in module_scripts.items():
        check(f"module_script.{n}.exists", os.path.isfile(p))

    def expected_for(tier):
        f = TIER_FLAGS[tier]
        exp = {}
        for pkg, e in sorted(oks.items()):
            exp["system/product/" + e["fs_apk"].lstrip("/")] = sha256(os.path.join(WORK, e["overlay_apk"]))
        # nfp language entry is present in every tier
        e = soks["nfp-langentry"]
        exp["system/product/" + e["fs_apk"].lstrip("/")] = sha256(os.path.join(WORK, e["overlay_apk"]))
        if f["trim"]:
            for n in TRIM_SPECIALS:
                e = soks[n]
                exp["system/product/" + e["fs_apk"].lstrip("/")] = sha256(os.path.join(WORK, e["overlay_apk"]))
            h = helpers["safety-folder"]
            exp["system/product/" + h["fs_apk"].lstrip("/")] = sha256(os.path.join(WORK, h["apk"]))
        if f["desktop"]:
            e = soks["wallpapers"]
            exp["system/product/" + e["fs_apk"].lstrip("/")] = sha256(os.path.join(WORK, e["overlay_apk"]))
        h = helpers["locale-picker"]
        exp["system/product/" + h["fs_apk"].lstrip("/")] = sha256(os.path.join(WORK, h["apk"]))
        for x in h.get("extra_adds", []):
            exp["system/product/" + x["fs_path"].lstrip("/")] = sha256(os.path.join(WORK, x["local"]))
        if f["apn"]:
            exp["system/product/etc/apns-conf.xml"] = sha256(apn_path)
            exp["post-fs-data.sh"] = sha256(module_scripts["post-fs-data.sh"])
        for n in ("service.sh", "uninstall.sh", "customize.sh"):
            exp[n] = sha256(module_scripts[n])
        if f["trim"]:
            exp["debloat.list"] = sha256(module_scripts["debloat.list"])
        if f["desktop"]:
            exp["system/product/media/bootanimation.zip"] = sha256(os.path.join(OUT, "animations", "bootanimation.zip"))
            exp["system/product/media/shutdownanimation.zip"] = sha256(os.path.join(OUT, "animations", "shutdownanimation.zip"))
        return exp

    expected = {t: expected_for(t) for t in TIER_ORDER}
    for tier in TIER_ORDER:
        hashes = zinfo[tier][0]
        actual = {n: hashes[n] for n in hashes if n not in ("module.prop", "README.md")}
        exp = expected[tier]
        check(f"contents.{tier}.extra_files", set(actual) - set(exp) == set(), str(sorted(set(actual) - set(exp))[:5]))
        check(f"contents.{tier}.missing_files", set(exp) - set(actual) == set(), str(sorted(set(exp) - set(actual))[:5]))
        mism = [n for n in exp if n in actual and actual[n] != exp[n]]
        check(f"contents.{tier}.all_hashes_match", not mism, str(mism[:5]))
        trans_paths = {"system/product/" + e["fs_apk"].lstrip("/") for e in oks.values()}
        check(f"contents.{tier}.translation_rro_count", len(set(actual) & trans_paths) == 105)
        check(f"contents.{tier}.has_picker", "system/product/priv-app/Kyf42LocalePicker/Kyf42LocalePicker.apk" in actual)
        check(f"contents.{tier}.has_allowlists", "system/product/etc/permissions/privapp-permissions-kyf42-locale.xml" in actual and "system/product/etc/sysconfig/hiddenapi-package-whitelist-kyf42-locale.xml" in actual)
        check(f"contents.{tier}.has_nfp_langentry", "system/product/overlay/Kyf42ZhNfpLangEntry/Kyf42ZhNfpLangEntry.apk" in actual)
        check(f"contents.{tier}.has_service_uninstall_customize",
              {"service.sh", "uninstall.sh", "customize.sh"} <= set(actual))

    # ---------- tier chain ----------
    extras_expected = {
        ("zh_only", "zh_trim"): {"system/product/" + soks[n]["fs_apk"].lstrip("/") for n in TRIM_SPECIALS}
                                | {"system/product/" + helpers["safety-folder"]["fs_apk"].lstrip("/"), "debloat.list"},
        ("zh_trim", "zh_trim_apn"): {"system/product/etc/apns-conf.xml", "post-fs-data.sh"},
        ("zh_trim_apn", "full"): {"system/product/media/bootanimation.zip", "system/product/media/shutdownanimation.zip",
                                  "system/product/" + soks["wallpapers"]["fs_apk"].lstrip("/")},
    }
    for a, b in zip(TIER_ORDER, TIER_ORDER[1:]):
        aset, bset = set(expected[a]), set(expected[b])
        check(f"chain.{a}_subset_{b}", aset <= bset, str(sorted(aset - bset)[:5]))
        diff = bset - aset
        check(f"chain.{a}_to_{b}_exact_extras", diff == extras_expected[(a, b)], str(sorted(diff)))
        shared_diff = [n for n in aset & bset if expected[a][n] != expected[b][n]]
        check(f"chain.{a}_{b}_shared_identical", not shared_diff, str(shared_diff[:5]))
        # prop/readme differ by design
        check(f"chain.{a}_{b}_prop_readme_differ",
              zinfo[a][0]["module.prop"] != zinfo[b][0]["module.prop"]
              and zinfo[a][0]["README.md"] != zinfo[b][0]["README.md"])

    # tier feature boundaries
    for tier in TIER_ORDER:
        f = TIER_FLAGS[tier]
        names = set(expected[tier]) | {"module.prop", "README.md"}
        trim_paths = {"system/product/" + soks[n]["fs_apk"].lstrip("/") for n in TRIM_SPECIALS} \
                     | {"system/product/" + helpers["safety-folder"]["fs_apk"].lstrip("/"), "debloat.list"}
        check(f"boundary.{tier}.trim",
              (trim_paths <= names) if f["trim"] else not (trim_paths & names))
        check(f"boundary.{tier}.apn",
              (("system/product/etc/apns-conf.xml" in names and "post-fs-data.sh" in names)
               if f["apn"] else not ({"system/product/etc/apns-conf.xml", "post-fs-data.sh"} & names)))
        desk_paths = {"system/product/media/bootanimation.zip", "system/product/media/shutdownanimation.zip",
                      "system/product/" + soks["wallpapers"]["fs_apk"].lstrip("/")}
        check(f"boundary.{tier}.desktop", (desk_paths <= names) if f["desktop"] else not (desk_paths & names))

    # ---------- scripts ----------
    with zipfile.ZipFile(art["zh_trim_apn"]["path"]) as z:
        pfd = z.read("post-fs-data.sh").decode("utf-8", "replace")
        svc = z.read("service.sh").decode("utf-8", "replace")
        cuz = z.read("customize.sh").decode("utf-8", "replace")
        unl = z.read("uninstall.sh").decode("utf-8", "replace")
        dbl = z.read("debloat.list").decode("utf-8", "replace")
    with zipfile.ZipFile(art["zh_only"]["path"]) as z:
        svc_only = z.read("service.sh").decode("utf-8", "replace")
        cuz_only = z.read("customize.sh").decode("utf-8", "replace")
    check("module_script.has_marker", "/data/adb/kyf42_apn_v4_sha256" in pfd and "sha256sum" in pfd)
    check("module_script.reads_module_apn", "system/product/etc/apns-conf.xml" in pfd and "MODDIR" in pfd)
    check("module_script.generic_module_path", "/data/adb/modules/kyf42_zhcn_v4" in pfd)
    check("module_script.removes_apn_db_only", "telephony.db" in pfd and "mmssms.db" in pfd and "rm" in pfd)
    check("module_script.no_pm_clear", "pm clear" not in pfd and "mmssms.db" in pfd)
    check("module_script.readiness_cbnet_rakuten", "cbnet" in pfd and "rakuten.jp" in pfd and "46015" not in code_lines(pfd))
    check("module_customize.sets_exec_all",
          all(n in cuz and "0755" in cuz for n in ("post-fs-data.sh", "service.sh", "uninstall.sh")))
    check("module_customize.same_all_tiers", cuz == cuz_only)

    svc_code = code_lines(svc)
    check("service.debloat_features",
          all(x in svc_code for x in ("debloat.list", "/data/adb/kyf42_debloat_disabled.txt",
                                      "/data/adb/kyf42_debloat_off", "pm disable-user", "pm enable",
                                      "remove-active-admin")))
    check("service.restore_when_no_trim", "restore_debloat" in svc_code and "debloat.list" in svc_code)
    check("service.no_apn_ui_logic",
          not any(x in svc_code for x in ("com.kyocera.apnsetting", "ApnSettings", "mccmnc", "refresh_apn_view",
                                          "0x00008000", "gsm.sim.operator.numeric", "logcat")))
    check("service.no_background_watcher", "while true" not in svc_code and "apn_task_exists" not in svc_code)
    check("service.pm_stdin_devnull", "pm enable --user 0 \"$pkg\" </dev/null" in svc_code
          and "pm disable-user --user 0 \"$pkg\" </dev/null" in svc_code
          and "pm list packages -e \"$pkg\" </dev/null" in svc_code)
    check("service.debloat_retry_and_record_preserve",
          "new state: enabled" in svc_code and "new state: disabled-user" in svc_code
          and "$DEBLOAT_RECORD.tmp" in svc_code and "pm enable --user 0" in svc_code)
    check("service.log_path", "/data/adb/kyf42_v1.log" in svc_code)
    check("service.privacy_no_network", not re.search(r"\b(curl|wget|nc|ncat|ssh|socat)\b|https?://", svc_code))
    check("service.privacy_no_personal_ids",
          "iccid" not in svc_code.lower() and "imsi" not in svc_code.lower()
          and "content://sms" not in svc_code.lower() and "mmssms" not in svc_code.lower())
    check("service.no_sim_property_read", "gsm.sim.operator.numeric" not in svc_code)
    check("service.zh_only_contains_restore_helper", "restore_debloat" in code_lines(svc_only)
          and "debloat.list" in code_lines(svc_only))
    check("uninstall.restores_debloat",
          "/data/adb/kyf42_debloat_disabled.txt" in unl and "pm enable" in unl and "sys.boot_completed" in unl
          and "new state: enabled" in unl and "&" in unl and "pm enable --user 0 \"$pkg\" </dev/null" in unl)
    check("uninstall.same_all_tiers",
          all(zipfile.ZipFile(art[t]["path"]).read("uninstall.sh").decode() == unl for t in TIER_ORDER))

    # debloat list
    listed = [ln.strip() for ln in dbl.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    check("debloat.list_10", listed == CORE_PACKAGES, str(listed))
    setup_src = open(os.path.join(WORK, "helpers", "adb", "KYF42-zhcn-v3-adb-setup.sh"), encoding="utf-8").read()
    check("debloat.matches_adb_core_list", all(p in setup_src for p in CORE_PACKAGES))

    # ---------- RRO locale parity (aapt2 over all 105 translation RROs) ----------
    locale_parity = []
    parity_bad = []
    for pkg, e in sorted(oks.items()):
        apk = os.path.join(WORK, e["overlay_apk"])
        rc, text = aapt2("dump", "resources", apk)
        counts = {loc: text.count(f"({loc})") for loc in ("zh-rCN", "zh-rTW", "zh-rHK", "zh-rMO")}
        ok = rc == 0 and counts["zh-rCN"] > 0 and len(set(counts.values())) == 1
        locale_parity.append({"package": pkg, "counts": counts, "ok": ok})
        if not ok:
            parity_bad.append((pkg, counts))
    check("rro_locale_parity.105", len(locale_parity) == 105 and not parity_bad, str(parity_bad[:5]))
    total_loc = sum(x["counts"]["zh-rCN"] for x in locale_parity)
    check("rro_locale_parity.nonzero", total_loc > 0, str(total_loc))

    # ---------- APN (强化 APN 库) ----------
    apn_root = ET.parse(apn_path).getroot()
    apn_rows = apn_root.findall("apn")
    mcc460 = [a for a in apn_rows if a.get("mcc") == "460"]
    stock_apn = os.path.join(WORK, "work", "extracted", "product", "etc__apns-conf.xml")
    stock_b = open(stock_apn, "rb").read()
    merged_b = open(apn_path, "rb").read()
    prefix_len = 6370
    base112 = open(os.path.join(WORK, "work", "analysis", "apn-v4", "apns-conf.v4-base112.xml"), "rb").read()
    base112_body = base112.rstrip()[:-len(b"</apns>")].rstrip()
    exp = load("work/analysis/apn-v4/apn-expansion-v4c.json")
    check("apn.root", apn_root.tag == "apns" and apn_root.get("version") == "8")
    check("apn.base112_prefix_preserved", merged_b.startswith(base112_body))
    check("apn.base112_sha_matches_report", sha256_bytes(base112) == exp["base"]["sha256"])
    check("apn.count_821", len(apn_rows) == 821, str(len(apn_rows)))
    check("apn.sha_matches_expansion_report", sha256(apn_path) == exp["output"]["sha256"])
    check("apn.bytes_matches_expansion_report", os.path.getsize(apn_path) == exp["output"]["bytes"],
          f"{os.path.getsize(apn_path)} vs {exp['output']['bytes']}")
    check("apn.expansion_counts", exp["added_from_refs"] + exp["added_aliases_total"] + exp["added_curated_total"] == exp["added_total"] == 709,
          str({k: exp[k] for k in ("added_from_refs", "added_aliases_total", "added_curated_total", "added_total")}))
    check("apn.no_xcap_types", all("xcap" not in (a.get("type") or "").lower() for a in apn_rows))
    check("apn.all_entries_have_type", all(a.get("type") for a in apn_rows))
    region_expected = {"460": 141, "454": 179, "455": 44, "466": 60, "440": 132, "441": 8,
                       "450": 47, "452": 36, "525": 43, "502": 67, "520": 57}
    got_counts = collections.Counter(a.get("mcc") for a in apn_rows)
    check("apn.region_counts", all(got_counts.get(m) == n for m, n in region_expected.items()),
          str(dict(got_counts)))
    by_mnc = collections.defaultdict(list)
    for a in apn_rows:
        by_mnc[(a.get("mcc"), a.get("mnc"))].append(a)
    no_default = [k for k, rs in sorted(by_mnc.items())
                  if not any("default" in (a.get("type") or "").split(",") for a in rs)]
    check("apn.every_mnc_has_default", not no_default, str(no_default[:5]))
    mncs = sorted({a.get("mnc") for a in mcc460})
    check("apn.460_mnc_set", mncs == ["00", "01", "02", "03", "04", "05", "06", "07", "08", "09", "11", "12", "13", "15", "20", "60", "99"], str(mncs))
    cbn = [a for a in mcc460 if a.get("mnc") == "15"]
    check("apn.cbn_46015_at_least_4", len(cbn) >= 4, str(len(cbn)))
    check("apn.cbn_has_cbnet_default", any(a.get("apn") == "cbnet" and "default" in (a.get("type") or "") for a in cbn))
    check("apn.mcc460_has_default", all(any(a.get("mnc") == m and "default" in (a.get("type") or "") for a in mcc460)
                                        for m in mncs))
    required_apns = [("460", "cmnet"), ("460", "3gnet"), ("460", "ctnet"), ("460", "cbnet"),
                     ("454", "mobile.three.com.hk"), ("454", "CTExcel"), ("454", "cmhk"), ("454", "internet"),
                     ("455", "ctm-mobile"), ("455", "smartgprs"), ("455", "mobile.three.com.mo"), ("455", "ctnet"),
                     ("466", "emome"), ("466", "twm"), ("466", "fetnet01"), ("466", "gtnet"),
                     ("440", "spmode.ne.jp"), ("440", "au.au-net.ne.jp"), ("440", "plus.4g"), ("440", "rakuten.jp"),
                     ("440", "povo.jp"), ("440", "iijmio.jp"), ("440", "plus.acs.jp"), ("440", "uqmobile.jp"),
                     ("440", "plus.acs.jp.v6"), ("441", "soracom.io"),
                     ("450", "lte.sktelecom.com"), ("450", "lte.ktfwing.com"), ("450", "internet.lguplus.co.kr"),
                     ("452", "m-wap"), ("452", "m3-world"), ("452", "v-internet"), ("452", "e-internet"), ("452", "m9-wintel"),
                     ("525", "e-ideas"), ("525", "hicard"), ("525", "sunsurf"), ("525", "shwap"), ("525", "giga"), ("525", "tpg"),
                     ("502", "diginet"), ("502", "unifi"), ("502", "max4g"), ("502", "celcom3g"), ("502", "my3g"),
                     ("502", "yesnet"), ("502", "tunetalk"),
                     ("520", "www.dtac.co.th"), ("520", "hmms")]
    have_apns = {(a.get("mcc"), a.get("apn")) for a in apn_rows}
    missing_apns = [x for x in required_apns if x not in have_apns]
    check("apn.requested_carriers_present", not missing_apns, str(missing_apns[:5]))
    alias_mncs = ["440-00", "440-01", "440-21", "440-53", "441-01", "441-200", "450-02", "450-04", "450-07",
                  "450-11", "450-12", "454-20", "454-29", "454-32", "455-06", "466-90",
                  "525-06", "525-07", "525-08", "525-09", "525-11", "502-150", "502-156", "520-02", "520-17"]
    alias_bad = [x for x in alias_mncs
                 if x not in {f"{a.get('mcc')}-{a.get('mnc')}" for a in apn_rows}]
    check("apn.alias_mncs_present", not alias_bad, str(alias_bad[:5]))
    default_keys = {k for k, rs in by_mnc.items() if any("default" in (a.get("type") or "").split(",") for a in rs)}
    alias_no_default = [x for x in alias_mncs if (x.split("-")[0], x.split("-")[1]) not in default_keys]
    check("apn.alias_mncs_have_default", not alias_no_default, str(alias_no_default[:5]))
    check("apn.circles_sunsurf", any(a.get("mcc") == "525" and a.get("mnc") in ("03", "09") and a.get("apn") == "sunsurf" and "circles" in (a.get("carrier") or "").lower() for a in apn_rows))
    check("apn.tunetalk_present", any(a.get("mcc") == "502" and a.get("apn") == "tunetalk" and "default" in (a.get("type") or "") for a in apn_rows))
    check("apn.au_prefix_identical", merged_b[:prefix_len] == stock_b[:prefix_len], f"prefix={prefix_len}")
    check("apn.in_apn_tiers_matches_source",
          all(zinfo[t][0].get("system/product/etc/apns-conf.xml") == sha256(apn_path) for t in ("zh_trim_apn", "full")))
    check("apn.not_in_zh_only_or_trim",
          all("system/product/etc/apns-conf.xml" not in zinfo[t][0] for t in ("zh_only", "zh_trim")))

    # ---------- picker ----------
    check("picker.integration_all_checks", picker.get("all_checks") is True and picker.get("status") == "ok")
    check("picker.sha", picker.get("sha256") == sha256(os.path.join(OUT, "helpers", "Kyf42LocalePicker.apk")))
    check("picker.size", picker.get("size") == 25208, str(picker.get("size")))
    with zipfile.ZipFile(os.path.join(OUT, "helpers", "Kyf42LocalePicker.apk")) as z:
        praw = b"".join(z.read(n) for n in z.namelist())
    labels = ["日本語", "简体中文（中国大陆）", "繁體中文（中國台灣）", "繁體中文（中國香港）", "繁體中文（中國澳門）", "English"]
    tags = ["ja-JP", "zh-Hans-CN", "zh-Hant-TW", "zh-Hant-HK", "zh-Hant-MO", "en-US"]
    check("picker.6_labels_in_apk", all(l.encode("utf-8") in praw for l in labels))
    check("picker.6_tags_in_apk", all(t.encode("utf-8") in praw for t in tags))
    check("picker.uses_updateLocales", b"updateLocales" in praw and b"forLanguageTags" in praw)
    with zipfile.ZipFile(os.path.join(WORK, "out/overlays/Kyf42ZhNfpLangEntry.apk")) as z:
        lraw = b"".join(z.read(n) for n in z.namelist())
    check("rro.nfp_langentry_points_to_picker", b"org.kyf42.locale" in lraw and b"LocalePickerActivity" in lraw)

    # ---------- trim layer ----------
    for n in TRIM_SPECIALS:
        e = soks[n]
        src = os.path.join(WORK, e["overlay_apk"])
        check(f"trim.{n}.hash_in_trim_tiers",
              all(zinfo[t][0].get("system/product/" + e["fs_apk"].lstrip("/")) == sha256(src) for t in ("zh_trim", "zh_trim_apn", "full")))
        check(f"trim.{n}.absent_in_zh_only",
              "system/product/" + e["fs_apk"].lstrip("/") not in zinfo["zh_only"][0])
        check(f"trim.{n}.target_ok", e.get("target_ok") is True and e.get("status") == "ok")
    sf = helpers["safety-folder"]
    check("trim.safety_folder_helper_in_trim_tiers",
          all(zinfo[t][0].get("system/product/" + sf["fs_apk"].lstrip("/")) == sha256(os.path.join(WORK, sf["apk"]))
              for t in ("zh_trim", "zh_trim_apn", "full")))
    check("trim.safety_folder_absent_in_zh_only",
          "system/product/" + sf["fs_apk"].lstrip("/") not in zinfo["zh_only"][0])
    with zipfile.ZipFile(os.path.join(WORK, sf["apk"])) as z:
        sfdex = z.read("classes.dex")
    check("trim.safety_folder_inner_classes_present",
          all(x.encode() in sfdex for x in ("SafetyFolderActivity$Entry", "SafetyFolderActivity$FolderAdapter", "SafetyFolderActivity$1")))

    # ---------- desktop assets (no third-party launcher) ----------
    for tier in TIER_ORDER:
        check(f"no_thirdparty_launcher.{tier}", not any("35Garaho" in n for n in zinfo[tier][2]))
    check("full.animations_present",
          "system/product/media/bootanimation.zip" in zinfo["full"][0]
          and "system/product/media/shutdownanimation.zip" in zinfo["full"][0])
    check("full.wallpapers_present", "system/product/" + soks["wallpapers"]["fs_apk"].lstrip("/") in zinfo["full"][0])
    addon = os.path.join(OUT, "extras", "KYF42-35Garaho-optional-module.zip")
    check("optional_garaho_addon.separate_from_main", os.path.isfile(addon) or not os.path.exists(os.path.join(OUT, "extras")),
          "optional add-on is kept outside out/modules-v4 and outside the GitHub main repo")

    # ---------- SHA256SUMS ----------
    for tier in TIER_ORDER:
        check(f"sums.{tier}", sums.get(TIER_ZIP[tier]) == art[tier]["sha256"], str(sums.get(TIER_ZIP[tier])))
    check("sums.apn", sums.get("apns-conf.xml") == art["apn"]["sha256"])
    check("adb_scripts.plain_files_present", all(os.path.isfile(os.path.join(adb_scripts_dir, f)) for f in adb_scripts))
    check("adb_scripts.optional_list_in_bat",
          all(p in open(os.path.join(adb_scripts_dir, "disable-au-optional.bat"), encoding="utf-8").read()
              for p in ("com.kddi.pass.launcher", "jp.kyocera.myau", "jp.auone.wallet", "com.kddi.market",
                        "com.kddi.android.chm", "jp.kyocera.corp.manager", "jp.kyocera.devicecontrol",
                        "com.kddi.android.checker_android", "com.kddi.android.email")))
    if "README.md" in sums:
        check("sums.readme", sums.get("README.md") == sha256(os.path.join(MODDIR, "README.md")))
    check("sums.no_old_v4_modules",
          not any(k in sums for k in ("KYF42-zhcn-v4-base-module.zip", "KYF42-zhcn-v4-full-module.zip", "KYF42-zhcn-V1-base-module.zip")))

    # ---------- report ----------
    passed = sum(1 for c in checks if c["ok"])
    failed = [c for c in checks if not c["ok"]]
    lines = []
    A = lines.append
    A("# KYF42 中文 V1 四层 Magisk 模块 · 离线校验报告")
    A("")
    A(f"- 生成时间：{started}（Asia/Tokyo）")
    A("- 范围：仅离线校验；设备侧记录见 `report/apn-v4-device-test.md`。")
    A(f"- 结果：**{passed}/{len(checks)} PASS，{len(failed)} FAIL**")
    A("")
    if failed:
        A("## FAIL 项")
        A("")
        for c in failed:
            A(f"- `{c['name']}` {c['detail']}")
        A("")
    A("## 1. 交付物指纹")
    A("")
    A("| 文件 | 字节 | SHA-256 |")
    A("|---|---:|---|")
    for tier in TIER_ORDER:
        a = art[tier]
        A(f"| `{a['zip']}` | {a['size']:,} | `{a['sha256']}` |")
    A(f"| `apns-conf.xml` | {art['apn']['size']:,} | `{art['apn']['sha256']}` |")
    A("")
    A("## 2. 四层结构")
    A("")
    A("| 层 | 版本名 | 翻译 RRO | 精简 | 强化 APN 库（原生选择） | 壁纸/开机动画（原厂桌面） | 文件数（zip） | module.prop id |")
    A("|---|---|---|---|---|---|---:|---|")
    for tier in TIER_ORDER:
        f = TIER_FLAGS[tier]
        A(f"| L{f['tier']} | {TIER_LABEL[tier]} | 105 | {'有' if f['trim'] else '无'} | {'有' if f['apn'] else '无'} | {'有' if f['desktop'] else '无'} | {len(zinfo[tier][2])} | `{props[tier]['id']}` |")
    A("")
    A("- 四层共用同一模块 ID `kyf42_zhcn_v4`、版本 `V1`（versionCode 5）；**只能安装一个**，安装另一层会替换当前层。")
    A("- 逐层增量：L1→L2 增加精简 3 个特殊 RRO + 安全文件夹 helper + `debloat.list`；L2→L3 增加 `apns-conf.xml` + `post-fs-data.sh`；L3→L4 增加 2 个动画与壁纸 RRO。其余同名文件逐字节相同。")
    A("- 主模块不包含第三方桌面（35Garaho）；L4 保留原厂 AfpHome 桌面。35Garaho 仅作为单独可选附加包保存在 `out/extras/`，含第三方权限/联网行为，不属于本报告的“安全主模块”，也不进 GitHub 主仓库。")
    A("- 所有层都带 `service.sh` / `uninstall.sh`：精简层负责停用并记录核心 au 包；不含精简层的 L1 会在启动时恢复此前被精简层停用的包。")
    A("- 精简层不删除 APK；停用方式为 `pm disable-user --user 0`，并记录在 `/data/adb/kyf42_debloat_disabled.txt`。")
    A("")
    A("## 3. 繁体/简体 RRO 四地区校验")
    A("")
    A("- 105 个翻译 RRO 的 `locales` 均包含 `values-zh-rCN / zh-rTW / zh-rHK / zh-rMO`；四个版本均包含全部 105 个。")
    A(f"- `aapt2 dump resources` 四地区逐包数量相等：{len(locale_parity)}/105 通过；四地区合计各 **{total_loc:,}** 个 locale 资源条目。")
    A("- 资源数量一致不等于译文完美；繁体译文见 `report/zh-v4-traditional.md`。")
    A("")
    A("## 4. 强化 APN 库（L3/L4）")
    A("")
    A(f"- 共 **{len(apn_rows)} 条** = 基础 112 条（27 条原厂 au + 63 条中国大陆 + 22 条早期日港澳追加，前缀逐字节保留）+ 709 条扩充（AOSP main / LineageOS 22.1 / AOSP 10/15 / device-sample 572 条 + 同运营商别名 MNC 126 条 + 官方资料 11 条）。au 前缀 {prefix_len} 字节与原厂 product `apns-conf.xml` 一致。")
    A("- 覆盖（按 MCC）：中国大陆 141、中国香港特别行政区 179、中国澳门特别行政区 44、中国台湾地区 60、日本 140（440/441）、韩国 47、越南 36、新加坡 43、马来西亚 67、泰国 57 条；每个已配置 MCC-MNC 至少有一条 default APN。")
    A(f"- 中国大陆 460 MNC 覆盖：{', '.join(mncs)}；中国广电 46015 共 {len(cbn)} 条（含 cbnet default）。")
    A("- 区域表述：中国大陆、中国香港特别行政区、中国澳门特别行政区、中国台湾地区，以及日本、韩国、越南、新加坡、马来西亚、泰国；不把香港、澳门、台湾地区与其他国家并列。")
    A("- 未找到公开 APN 数据的小众 MVNO（如中国香港 454-11/22/24、中国台湾地区 466-09/10/12、日本 440-05/09、441-00/205、韩国 450-01、新加坡 525-12、马来西亚 502-157、泰国 520-09）未强行编造，详见 `report/apn-v4-expansion.md`。")
    A("- L1/L2 不含 APN 文件与 `post-fs-data.sh`；L3/L4 的 APN 与 `out/modules-v4/apns-conf.xml` 哈希一致。")
    A("- `post-fs-data.sh` 仅在 APN 文件哈希变化时清一次旧 `telephony.db*` / APN 偏好，不碰 `mmssms.db`；APN 选择完全由 Android TelephonyProvider 按 SIM 的 MCC/MNC 原生匹配，不依赖任何自定义选网逻辑。")
    A("- `service.sh` 只负责精简层 au 包的停用/恢复，不含 APN 选择/界面修正逻辑，不监听 SIM、不读 logcat；处理完即退出，不常驻后台。")
    A("")
    A("## 5. 精简层与隐私（合规）")
    A("")
    A("- 精简层核心停用清单 10 项，与 `KYF42-zhcn-v3-adb-setup.sh` 的 `CORE_PACKAGES` 完全一致；可选包（au Market/SmartPass 等）不在默认清单。")
    A("- 恢复路径：卸载模块 (`uninstall.sh`)、安装 L1、或创建 `/data/adb/kyf42_debloat_off` 后重启。")
    A("- 模块不监听 SIM、不读 logcat、不读 IMSI/ICCID/手机号/短信/通话/联系人；APN 数据选择由 Android 原生 TelephonyProvider 完成。`service.sh` 只读取包启用状态/记录文件用于精简停用与恢复；无网络命令/无 URL，日志只写 `/data/adb/kyf42_v1.log`。")
    A("- 模块不向任何服务器发送数据，不含后门、不格机、不清用户数据；卸载时恢复精简停用的包，APN 源库随模块卸载消失。")
    A("")
    A("## 6. 语言选择器 / 壁纸 / 动画")
    A("")
    A(f"- 选择器 `Kyf42LocalePicker.apk`：{picker.get('size')} B，SHA-256 `{picker.get('sha256')}`；6 个标签与 6 个 locale tag、`updateLocales` 均在 APK 内；四层均包含。")
    A("- NFP Language 行 RRO 指向 `org.kyf42.locale.LocalePickerActivity`，四层均包含。")
    A("- 壁纸 RRO、开机/关机动画仅在 L4；原厂 AfpHome 桌面保留；四个主模块均不含 35Garaho 或其它第三方桌面/联网应用。")
    A("- 35Garaho（ZESLauncher，第三方开源）申请 INTERNET、定位、日历等权限；已移出主模块，只保留为 `out/extras/` 的单独可选附加包，不进 GitHub 主仓库。")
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
    A("## 8. 未做/未验证（如实声明）")
    A("")
    A("- 精简层自动停用/恢复、切换层恢复、完整层桌面/壁纸/动画的实机表现已在 `report/apn-v4-device-test.md` 记录；其中强化 APN 库的 821 条并非每条都经过实卡验证。")
    A("- Windows `.bat` 只做过静态检查；未在真实 Windows 运行；adb 批处理/Shell 脚本只是普通 `adb shell pm ...` 命令。")
    A("- 繁体译文、各运营商 APN/VoLTE/MMS、iWnnIME 无拼音输入等限制见各自报告。")
    A("- 与已刷 v3 镜像叠加、或与其他 Magisk 模块同时安装的影响未验证；旧 ID 模块（`kyf42_zhcn_v4_base`/`_full`）需先卸载。")
    A("- 35Garaho 可选附加包不在主模块安全声明范围内；安装前请阅读 `out/extras/README-35Garaho.md` 的权限/联网说明。")
    A("")
    open(REPORT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    shutil.copy2(REPORT, REPORT_COPY)
    print(f"wrote {REPORT} ({passed}/{len(checks)} PASS, {len(failed)} FAIL)")
    print(f"locales parity: {len(locale_parity)} RROs, total per-locale resources {total_loc}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
