#!/usr/bin/env python3
"""Static verification for the KYF42 keypad language picker v4 (org.kyf42.locale).

No device is contacted and no firmware/overlay/translation file is modified.
The verifier reads the built APK (out/helpers/Kyf42LocalePicker.apk), the
source project (helpers/locale-picker/) and the existing integration contract
(RRO, privapp allowlist, hidden-API whitelist, package lists), then writes:

  work/analysis/locale-picker-v4/verification.json
  work/analysis/locale-picker-v4/evidence/*.txt

Checks cover:
  * deliverable source project + build script + README
  * badging / manifest xmltree / resource table / six locale configurations
  * exact six native option names, six locale tags, fallback policy
  * dex classes, reflection-only hidden API call, key handling hooks
  * signature (v2 + v1), project certificate, platform-cert mismatch, zipalign
  * zip structure and pinned timestamps (reproducible build)
  * aapt2 compile/link re-run from source and R.java/resource equality
  * JVM unit tests for the pure-Java LocalePolicy
  * compatibility with the unchanged v3 RRO/allowlist/hiddenapi contract
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent
WORK = SRC.parents[1]
ANALYSIS = WORK / "work" / "analysis" / "locale-picker-v4"
BUILD = ANALYSIS / "build"
EVIDENCE = ANALYSIS / "evidence"
VERIFICATION = ANALYSIS / "verification.json"
APK = WORK / "out" / "helpers" / "Kyf42LocalePicker.apk"
V4_COPY = BUILD / "Kyf42LocalePicker.apk"
BUILD_INFO = BUILD / "build-info.json"
BUILD_SCRIPT = WORK / "scripts" / "build_locale_picker_v4.py"
RRO_APK = WORK / "out" / "overlays" / "Kyf42ZhNfpLangEntry.apk"
ALLOWLIST = WORK / "out" / "helpers" / "privapp-permissions-kyf42-locale.xml"
HIDDENAPI = WORK / "out" / "helpers" / "hiddenapi-package-whitelist-kyf42-locale.xml"
NFP_APK = WORK / "work" / "extracted" / "product" / "priv-app__KcNfpSettings__KcNfpSettings.apk"
V3_ARCHIVE = WORK / "work" / "analysis" / "locale-picker-v3" / "build" / "Kyf42LocalePicker.apk"
PACKAGES_CSV = WORK / "report" / "packages.csv"
HELPER_APPS = WORK / "report" / "helper-apps.json"

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"

PACKAGE = "org.kyf42.locale"
ACTIVITY = "org.kyf42.locale.LocalePickerActivity"
VERSION_CODE = "2"
VERSION_NAME = "2.0-v4"
EXPECTED_PERMISSIONS = [
    "android.permission.CHANGE_CONFIGURATION",
    "android.permission.WRITE_SETTINGS",
]
PROJECT_CERT_SHA256 = "434f39f6af7af754607c44b18d23ce99aa2b758937f6779584dec363cfd58e5a"
PROJECT_CERT_DN = "CN=KYF42 Local ZH-CN Overlay, O=Local Project, C=JP"
NFP_CERT_SHA256 = "43234ab507958801d2f1d7d3a8d97cc83ce10e7cc14c3789010273054b17605e"
V3_ARCHIVE_SHA256 = "9b8c38a1b7799e0f44b5eca81898587b2da84caeac95697f67bf13342ec2a751"

# (resource name, native label, locale tag, compiled config key)
OPTIONS = [
    ("locale_ja", "日本語", "ja-JP", ""),
    ("locale_zh_cn", "简体中文（中国大陆）", "zh-Hans-CN", "zh-rCN"),
    ("locale_zh_tw", "繁體中文（中國台灣）", "zh-Hant-TW", "zh-rTW"),
    ("locale_zh_hk", "繁體中文（中國香港）", "zh-Hant-HK", "zh-rHK"),
    ("locale_zh_mo", "繁體中文（中國澳門）", "zh-Hant-MO", "zh-rMO"),
    ("locale_en", "English", "en-US", "en"),
]
OPTION_TAGS = [item[2] for item in OPTIONS]
LABEL_NAMES = [item[0] for item in OPTIONS]
LOCALE_CONFIGS = ["", "en", "zh-rCN", "zh-rTW", "zh-rHK", "zh-rMO"]

FALLBACKS = [
    ["ja-JP", "en-US"],
    ["zh-Hans-CN", "zh-Hant-TW", "ja-JP", "en-US"],
    ["zh-Hant-TW", "zh-Hans-CN", "ja-JP", "en-US"],
    ["zh-Hant-HK", "zh-Hant-TW", "zh-Hans-CN", "en-US"],
    ["zh-Hant-MO", "zh-Hant-HK", "zh-Hans-CN", "en-US"],
    ["en-US", "ja-JP"],
]

# Independent oracle for the localized UI text (also checked against source XML).
UI_STRINGS = {
    "": {
        "app_name": "言語",
        "title": "言語",
        "selected": "選択中",
        "hint": "上下キーで選択、決定キーで切り替え\n数字キー 1〜6 で直接切り替え",
        "toast_changed": "言語を切り替えました",
        "toast_same": "現在の言語です",
        "toast_failed": "言語を切り替えできませんでした",
    },
    "en": {
        "app_name": "Language",
        "title": "Language",
        "selected": "Selected",
        "hint": "Up/Down to select, Center to confirm\n1–6 to switch directly",
        "toast_changed": "Language changed",
        "toast_same": "Already selected",
        "toast_failed": "Could not change language",
    },
    "zh-rCN": {
        "app_name": "语言",
        "title": "语言",
        "selected": "当前",
        "hint": "上下键选择，确认键切换\n数字键 1–6 直接切换",
        "toast_changed": "语言已切换",
        "toast_same": "已是当前语言",
        "toast_failed": "语言切换失败",
    },
    "zh-rTW": {
        "app_name": "語言",
        "title": "語言",
        "selected": "目前",
        "hint": "上下鍵選擇，確認鍵切換\n數字鍵 1–6 直接切換",
        "toast_changed": "語言已切換",
        "toast_same": "已是目前語言",
        "toast_failed": "語言切換失敗",
    },
    "zh-rHK": {
        "app_name": "語言",
        "title": "語言",
        "selected": "目前",
        "hint": "上下鍵選擇，確認鍵切換\n數字鍵 1–6 直接切換",
        "toast_changed": "語言已切換",
        "toast_same": "已是目前語言",
        "toast_failed": "語言切換失敗",
    },
    "zh-rMO": {
        "app_name": "語言",
        "title": "語言",
        "selected": "目前",
        "hint": "上下鍵選擇，確認鍵切換\n數字鍵 1–6 直接切換",
        "toast_changed": "語言已切換",
        "toast_same": "已是目前語言",
        "toast_failed": "語言切換失敗",
    },
}
UI_NAMES = ["app_name", "title", "selected", "hint", "toast_changed", "toast_same", "toast_failed"]
LOCALE_DIRS = {
    "": "values",
    "en": "values-en",
    "zh-rCN": "values-zh-rCN",
    "zh-rTW": "values-zh-rTW",
    "zh-rHK": "values-zh-rHK",
    "zh-rMO": "values-zh-rMO",
}
BADGING_LABEL_CONFIGS = {
    "": "",
    "en": "en",
    "zh-CN": "zh-rCN",
    "zh-TW": "zh-rTW",
    "zh-HK": "zh-rHK",
    "zh-MO": "zh-rMO",
}
EXPECTED_ENTRIES = [
    "AndroidManifest.xml",
    "res/drawable/list_selector.xml",
    "res/layout/activity_locale_picker.xml",
    "res/layout/locale_item.xml",
    "resources.arsc",
    "classes.dex",
    "META-INF/KYF42ZH.SF",
    "META-INF/KYF42ZH.RSA",
    "META-INF/MANIFEST.MF",
]
FIXED_ZIP_TIME = (1980, 1, 1, 0, 0, 0)


def discover_build_tools():
    candidates = []
    if os.environ.get("BUILD_TOOLS"):
        candidates.append(Path(os.environ["BUILD_TOOLS"]))
    sdk = os.environ.get("ANDROID_SDK") or os.environ.get("ANDROID_HOME")
    if not sdk:
        sdk = str(Path.home() / "Library" / "Android" / "sdk")
    bt_root = Path(sdk) / "build-tools"
    if bt_root.is_dir():
        def version_key(path):
            return [int(part) if part.isdigit() else 0 for part in path.name.split(".")]
        for version_dir in sorted((p for p in bt_root.iterdir() if p.is_dir()),
                                  key=version_key, reverse=True):
            candidates.append(version_dir)
    for candidate in candidates:
        if (candidate / "aapt2").is_file() and (candidate / "d8").is_file():
            return candidate
    raise SystemExit("Cannot find Android build-tools (set BUILD_TOOLS or ANDROID_SDK)")


def discover_java_home():
    candidates = []
    if os.environ.get("JAVA_HOME"):
        candidates.append(Path(os.environ["JAVA_HOME"]))
    candidates.append(Path("/Applications/Android Studio.app/Contents/jbr/Contents/Home"))
    javac = shutil.which("javac")
    if javac:
        candidates.append(Path(javac).resolve().parent.parent)
    for candidate in candidates:
        if (candidate / "bin" / "javac").is_file() and (candidate / "bin" / "java").is_file():
            return candidate
    raise SystemExit("Cannot find a JDK (set JAVA_HOME)")


def discover_android_jar():
    candidates = []
    if os.environ.get("ANDROID_JAR"):
        candidates.append(Path(os.environ["ANDROID_JAR"]))
    sdk = os.environ.get("ANDROID_SDK") or os.environ.get("ANDROID_HOME")
    if not sdk:
        sdk = str(Path.home() / "Library" / "Android" / "sdk")
    candidates.append(Path(sdk) / "platforms" / "android-29" / "android.jar")
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise SystemExit("Cannot find android-29 android.jar (set ANDROID_JAR or ANDROID_SDK)")


BUILD_TOOLS = discover_build_tools()
JAVA_HOME = discover_java_home()
ANDROID_JAR = discover_android_jar()
AAPT2 = BUILD_TOOLS / "aapt2"
DEXDUMP = BUILD_TOOLS / "dexdump"
APKSIGNER = BUILD_TOOLS / "apksigner"
ZIPALIGN = BUILD_TOOLS / "zipalign"
JAVAC = JAVA_HOME / "bin" / "javac"
JAVA = JAVA_HOME / "bin" / "java"

TOOL_ENV = dict(os.environ)
TOOL_ENV["JAVA_HOME"] = str(JAVA_HOME)
TOOL_ENV["PATH"] = str(JAVA_HOME / "bin") + os.pathsep + TOOL_ENV.get("PATH", "")
TOOL_ENV["TZ"] = "UTC"


class Report(object):
    def __init__(self):
        self.checks = {}
        self.details = {}
        self.warnings = []
        self.failures = []

    def check(self, name, condition, detail=None):
        ok = bool(condition)
        if name in self.checks:
            raise RuntimeError("duplicate check name: " + name)
        self.checks[name] = ok
        if detail is not None:
            self.details[name] = detail
        if not ok:
            self.failures.append(name)
        return ok

    def warn(self, message):
        self.warnings.append(message)

    def add_detail(self, key, value):
        self.details[key] = value


REPORT = Report()


def check(name, condition, detail=None):
    return REPORT.check(name, condition, detail)


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(cmd, timeout=240, check_rc=False):
    cmd = [str(part) for part in cmd]
    proc = subprocess.run(cmd, cwd=str(WORK), env=TOOL_ENV, capture_output=True,
                          text=True, timeout=timeout)
    if check_rc and proc.returncode != 0:
        raise RuntimeError("command failed (%d): %s\n%s\n%s" % (
            proc.returncode, " ".join(cmd), proc.stdout[-3000:], proc.stderr[-3000:]))
    return proc


def text_of(cmd):
    proc = run(cmd)
    return proc.stdout + proc.stderr


def write_evidence(name, content):
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / name).write_text(content, encoding="utf-8")


def android_unescape(text):
    """Decode the Android string escapes used in values/strings.xml."""
    mapping = {"n": "\n", "t": "\t", "'": "'", '"': '"', "\\": "\\", "@": "@", "?": "?"}
    out = []
    index = 0
    while index < len(text):
        char = text[index]
        if char == "\\" and index + 1 < len(text):
            nxt = text[index + 1]
            if nxt in mapping:
                out.append(mapping[nxt])
                index += 2
                continue
        out.append(char)
        index += 1
    return "".join(out)


def strip_java_comments(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def parse_strings_xml(path):
    root = ET.parse(str(path)).getroot()
    result = {}
    duplicates = []
    for element in root.findall("string"):
        name = element.get("name")
        if name in result:
            duplicates.append(name)
        raw = "".join(element.itertext())
        result[name] = {
            "raw": raw,
            "text": android_unescape(raw),
            "translatable": element.get("translatable"),
        }
    return result, duplicates


def parse_resource_dump(text):
    """Parse `aapt2 dump resources` into {(type, name): {config: value}}."""
    resources = {}
    current = None
    current_config = None
    buffer = None
    for line in text.splitlines():
        match = re.match(r"^    resource 0x[0-9a-f]+ (\w+)/(\w+)$", line)
        if match:
            current = (match.group(1), match.group(2))
            resources.setdefault(current, {})
            current_config = None
            buffer = None
            continue
        if current is None:
            continue
        match = re.match(r"^      \(([^)]*)\) ?(.*)$", line)
        if match:
            config = match.group(1)
            rest = match.group(2)
            if rest.startswith('"'):
                body = rest[1:]
                if body.endswith('"') and len(body) >= 1:
                    resources[current][config] = body[:-1]
                    current_config = None
                    buffer = None
                else:
                    buffer = [body]
                    current_config = config
            else:
                resources[current][config] = rest
                current_config = None
                buffer = None
            continue
        if buffer is not None:
            continuation = line[6:] if line.startswith("      ") else line
            if continuation.endswith('"'):
                buffer.append(continuation[:-1])
                resources[current][current_config] = "\n".join(buffer)
                buffer = None
                current_config = None
            else:
                buffer.append(continuation)
    return resources


def sig_info(apk_path, min_sdk=None, evidence_name=None):
    cmd = [APKSIGNER, "verify", "--verbose", "--print-certs"]
    if min_sdk is not None:
        cmd += ["--min-sdk-version", str(min_sdk)]
    cmd.append(apk_path)
    proc = run(cmd)
    text = proc.stdout + proc.stderr
    if evidence_name:
        write_evidence(evidence_name, "$ apksigner " + " ".join(str(c) for c in cmd[1:]) + "\n" + text)
    info = {
        "returncode": proc.returncode,
        "verifies": "Verifies" in text,
        "v1": bool(re.search(r"Verified using v1 scheme \(JAR signing\): true", text)),
        "v2": bool(re.search(r"Verified using v2 scheme \(APK Signature Scheme v2\): true", text)),
        "v3": bool(re.search(r"Verified using v3 scheme \(APK Signature Scheme v3\): true", text)),
        "v4": bool(re.search(r"Verified using v4 scheme \(APK Signature Scheme v4\): true", text)),
    }
    match = re.search(r"Signer #1 certificate DN: (.+)", text)
    info["cert_dn"] = match.group(1).strip() if match else None
    match = re.search(r"Signer #1 certificate SHA-256 digest: ([0-9a-f]+)", text)
    info["cert_sha256"] = match.group(1) if match else None
    return info


def parse_source_manifest():
    root = ET.parse(str(SRC / "AndroidManifest.xml")).getroot()
    uses_sdk = root.find("uses-sdk")
    app = root.find("application")
    activity = app.find("activity") if app is not None else None
    return {
        "root": root,
        "package": root.get("package"),
        "versionCode": root.get(ANDROID_NS + "versionCode"),
        "versionName": root.get(ANDROID_NS + "versionName"),
        "sharedUserId": root.get(ANDROID_NS + "sharedUserId"),
        "minSdk": uses_sdk.get(ANDROID_NS + "minSdkVersion") if uses_sdk is not None else None,
        "targetSdk": uses_sdk.get(ANDROID_NS + "targetSdkVersion") if uses_sdk is not None else None,
        "permissions": [e.get(ANDROID_NS + "name") for e in root.findall("uses-permission")],
        "app": app,
        "activity": activity,
        "activity_name": activity.get(ANDROID_NS + "name") if activity is not None else None,
        "activity_exported": activity.get(ANDROID_NS + "exported") if activity is not None else None,
        "activity_configChanges": activity.get(ANDROID_NS + "configChanges") if activity is not None else None,
        "activity_launchMode": activity.get(ANDROID_NS + "launchMode") if activity is not None else None,
        "activity_excludeFromRecents": (activity.get(ANDROID_NS + "excludeFromRecents")
                                        if activity is not None else None),
        "activity_intent_filters": (len(activity.findall("intent-filter"))
                                    if activity is not None else None),
        "app_usesNonSdkApi": app.get(ANDROID_NS + "usesNonSdkApi") if app is not None else None,
        "app_allowBackup": app.get(ANDROID_NS + "allowBackup") if app is not None else None,
        "app_extractNativeLibs": app.get(ANDROID_NS + "extractNativeLibs") if app is not None else None,
        "app_label": app.get(ANDROID_NS + "label") if app is not None else None,
        "app_theme": app.get(ANDROID_NS + "theme") if app is not None else None,
        "app_supportsRtl": app.get(ANDROID_NS + "supportsRtl") if app is not None else None,
    }


def group_counts(checks):
    groups = {}
    for name, ok in checks.items():
        prefix = name.split(":", 1)[0]
        entry = groups.setdefault(prefix, {"pass": 0, "fail": 0})
        entry["pass" if ok else "fail"] += 1
    return groups


def main():
    global APK, ANALYSIS, BUILD, EVIDENCE, VERIFICATION, V4_COPY, BUILD_INFO
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--apk", default=str(APK))
    parser.add_argument("--analysis", default=str(ANALYSIS))
    args = parser.parse_args()
    APK = Path(args.apk).resolve()
    ANALYSIS = Path(args.analysis).resolve()
    BUILD = ANALYSIS / "build"
    EVIDENCE = ANALYSIS / "evidence"
    VERIFICATION = ANALYSIS / "verification.json"
    V4_COPY = BUILD / "Kyf42LocalePicker.apk"
    BUILD_INFO = BUILD / "build-info.json"
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    BUILD.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # 0. Deliverables and artifacts
    # ------------------------------------------------------------------
    required_source_files = [
        "AndroidManifest.xml",
        "README.md",
        "src/org/kyf42/locale/LocalePolicy.java",
        "src/org/kyf42/locale/LocalePickerActivity.java",
        "tests/org/kyf42/locale/LocalePolicyTest.java",
        "tools/verify_v4.py",
        "res/values/strings.xml",
        "res/values-en/strings.xml",
        "res/values-zh-rCN/strings.xml",
        "res/values-zh-rTW/strings.xml",
        "res/values-zh-rHK/strings.xml",
        "res/values-zh-rMO/strings.xml",
        "res/values/styles.xml",
        "res/layout/activity_locale_picker.xml",
        "res/layout/locale_item.xml",
        "res/drawable/list_selector.xml",
    ]
    missing_source = [rel for rel in required_source_files if not (SRC / rel).is_file()]
    check("deliverable:source_project_files", not missing_source,
          {"missing": missing_source, "root": str(SRC.relative_to(WORK))})
    check("deliverable:build_script", BUILD_SCRIPT.is_file() and
          BUILD_SCRIPT.read_text(encoding="utf-8").startswith("#!/usr/bin/env python3"),
          str(BUILD_SCRIPT.relative_to(WORK)))
    check("deliverable:apk_exists", APK.is_file(), str(APK.relative_to(WORK)))
    if not APK.is_file():
        REPORT.details["failures"] = REPORT.failures
        print("FAIL: missing APK %s" % APK)
        return 1

    apk_size = APK.stat().st_size
    apk_sha = sha256(APK)
    check("artifact:apk_size", apk_size > 0, apk_size)
    check("artifact:sha256_format", bool(re.fullmatch(r"[0-9a-f]{64}", apk_sha)), apk_sha)
    check("artifact:v4_copy_matches", V4_COPY.is_file() and sha256(V4_COPY) == apk_sha,
          {"path": str(V4_COPY.relative_to(WORK)), "exists": V4_COPY.is_file(),
           "sha256": sha256(V4_COPY) if V4_COPY.is_file() else None})
    check("artifact:distinct_from_v3", apk_sha != V3_ARCHIVE_SHA256, apk_sha)

    # ------------------------------------------------------------------
    # 1. Source manifest
    # ------------------------------------------------------------------
    src_manifest = parse_source_manifest()
    check("source_manifest:package", src_manifest["package"] == PACKAGE, src_manifest["package"])
    check("source_manifest:version",
          (src_manifest["versionCode"], src_manifest["versionName"]) == (VERSION_CODE, VERSION_NAME),
          {"versionCode": src_manifest["versionCode"], "versionName": src_manifest["versionName"]})
    check("source_manifest:sdk_29",
          (src_manifest["minSdk"], src_manifest["targetSdk"]) == ("29", "29"),
          {"minSdk": src_manifest["minSdk"], "targetSdk": src_manifest["targetSdk"]})
    check("source_manifest:permissions_exact",
          src_manifest["permissions"] == EXPECTED_PERMISSIONS, src_manifest["permissions"])
    check("source_manifest:no_shared_user_id", src_manifest["sharedUserId"] is None,
          src_manifest["sharedUserId"])
    check("source_manifest:usesNonSdkApi_true", src_manifest["app_usesNonSdkApi"] == "true",
          src_manifest["app_usesNonSdkApi"])
    check("source_manifest:activity_component",
          src_manifest["activity_name"] == ACTIVITY, src_manifest["activity_name"])
    check("source_manifest:activity_exported", src_manifest["activity_exported"] == "true",
          src_manifest["activity_exported"])
    check("source_manifest:activity_configChanges",
          src_manifest["activity_configChanges"] == "locale|layoutDirection",
          src_manifest["activity_configChanges"])
    check("source_manifest:activity_launchMode", src_manifest["activity_launchMode"] == "singleTop",
          src_manifest["activity_launchMode"])
    check("source_manifest:activity_excludeFromRecents",
          src_manifest["activity_excludeFromRecents"] == "true",
          src_manifest["activity_excludeFromRecents"])
    check("source_manifest:no_launcher_intent_filter",
          src_manifest["activity_intent_filters"] == 0, src_manifest["activity_intent_filters"])
    check("source_manifest:allowBackup_false", src_manifest["app_allowBackup"] == "false",
          src_manifest["app_allowBackup"])
    check("source_manifest:extractNativeLibs_false",
          src_manifest["app_extractNativeLibs"] == "false", src_manifest["app_extractNativeLibs"])
    check("source_manifest:supportsRtl_true", src_manifest["app_supportsRtl"] == "true",
          src_manifest["app_supportsRtl"])
    check("source_manifest:theme_and_labels",
          src_manifest["app_theme"] == "@style/LocalePickerTheme"
          and src_manifest["app_label"] == "@string/app_name"
          and src_manifest["activity"].get(ANDROID_NS + "label") == "@string/title",
          {"theme": src_manifest["app_theme"], "app_label": src_manifest["app_label"]})

    # ------------------------------------------------------------------
    # 2. Source strings + label/tag order
    # ------------------------------------------------------------------
    source_strings = {}
    source_duplicates = []
    for config, dirname in LOCALE_DIRS.items():
        strings_path = SRC / "res" / dirname / "strings.xml"
        if strings_path.is_file():
            parsed, dups = parse_strings_xml(strings_path)
            source_strings[config] = parsed
            source_duplicates.extend("%s:%s" % (dirname, name) for name in dups)
        else:
            source_strings[config] = {}
    check("source_strings:all_locale_dirs_present",
          all((SRC / "res" / d / "strings.xml").is_file() for d in LOCALE_DIRS.values()),
          sorted(d for d in LOCALE_DIRS.values() if not (SRC / "res" / d / "strings.xml").is_file()))
    check("source_strings:no_duplicate_names", not source_duplicates, source_duplicates)

    default_strings = source_strings[""]
    check("source_strings:native_labels_translatable_false",
          all(default_strings.get(name, {}).get("translatable") == "false" for name in LABEL_NAMES),
          {name: default_strings.get(name, {}).get("translatable") for name in LABEL_NAMES})
    check("source_strings:native_labels_not_overridden",
          all(name not in source_strings[config]
              for config in LOCALE_CONFIGS if config != ""
              for name in LABEL_NAMES),
          [name for config in LOCALE_CONFIGS if config != ""
           for name in LABEL_NAMES if name in source_strings[config]])
    check("source_strings:exact_native_labels",
          [default_strings.get(name, {}).get("text") for name in LABEL_NAMES] ==
          [item[1] for item in OPTIONS],
          {name: default_strings.get(name, {}).get("text") for name in LABEL_NAMES})
    check("source_strings:fullwidth_parens_and_zhongguo",
          all(("（" in label and "）" in label and ("中国" in label or "中國" in label))
              for name, label, _, _ in OPTIONS
              if name.startswith("locale_zh")),
          [item[1] for item in OPTIONS if item[0].startswith("locale_zh")])
    check("source_strings:ui_names_present_everywhere",
          all(set(UI_NAMES) <= set(source_strings[config]) for config in LOCALE_CONFIGS),
          {config: sorted(set(UI_NAMES) - set(source_strings[config])) for config in LOCALE_CONFIGS})
    check("source_strings:ui_strings_exact",
          all(source_strings[config].get(name, {}).get("text") == UI_STRINGS[config][name]
              for config in LOCALE_CONFIGS for name in UI_NAMES),
          {config: {name: source_strings[config].get(name, {}).get("text")
                    for name in UI_NAMES if source_strings[config].get(name, {}).get("text") != UI_STRINGS[config][name]}
           for config in LOCALE_CONFIGS})
    check("source_strings:no_trailing_periods",
          all(not source_strings[config][name]["text"].rstrip().endswith(("。", ".", "．"))
              and "。" not in source_strings[config][name]["text"]
              for config in LOCALE_CONFIGS for name in UI_NAMES),
          {config: [name for name in UI_NAMES
                    if source_strings[config][name]["text"].rstrip().endswith(("。", ".", "．"))
                    or "。" in source_strings[config][name]["text"]]
           for config in LOCALE_CONFIGS})
    check("source_strings:hint_has_two_lines_and_number_keys",
          all(source_strings[config]["hint"]["text"].count("\n") == 1
              and "1" in source_strings[config]["hint"]["text"].split("\n")[1]
              and "6" in source_strings[config]["hint"]["text"].split("\n")[1]
              for config in LOCALE_CONFIGS),
          {config: source_strings[config]["hint"]["text"] for config in LOCALE_CONFIGS})
    check("source_strings:selected_markers",
          {config: source_strings[config]["selected"]["text"] for config in LOCALE_CONFIGS} ==
          {"": "選択中", "en": "Selected", "zh-rCN": "当前",
           "zh-rTW": "目前", "zh-rHK": "目前", "zh-rMO": "目前"},
          {config: source_strings[config]["selected"]["text"] for config in LOCALE_CONFIGS})

    locale_policy_src = (SRC / "src" / "org" / "kyf42" / "locale" / "LocalePolicy.java").read_text(encoding="utf-8")
    activity_src = (SRC / "src" / "org" / "kyf42" / "locale" / "LocalePickerActivity.java").read_text(encoding="utf-8")
    activity_code = strip_java_comments(activity_src)
    policy_code = strip_java_comments(locale_policy_src)
    option_constants = dict(re.findall(
        r'static final String (OPTION_\w+) = "([^"]+)";', locale_policy_src))
    options_block = re.search(r"private static final String\[\] OPTIONS = \{(.*?)\};", locale_policy_src, re.S)
    option_tokens = ([token.strip() for token in options_block.group(1).split(",") if token.strip()]
                     if options_block else [])
    parsed_options = [option_constants.get(token, token.strip('"')) for token in option_tokens]
    check("source_policy:option_order_exact", parsed_options == OPTION_TAGS, parsed_options)
    label_block = re.search(r"private static final int\[\] LABEL_IDS = \{(.*?)\};", activity_src, re.S)
    parsed_labels = re.findall(r"R\.string\.(\w+)", label_block.group(1)) if label_block else []
    check("source_activity:label_order_exact", parsed_labels == LABEL_NAMES, parsed_labels)
    check("source_activity:label_and_tag_same_index",
          bool(re.search(r"new Option\(tags\.get\(i\),\s*getString\(LABEL_IDS\[i\]\)\)", activity_src)),
          "new Option(tags.get(i), getString(LABEL_IDS[i]))")
    fallback_block = re.search(
        r"private static final String\[\]\[\] FALLBACKS = \{(.*?)\n    \};",
        locale_policy_src, re.S)
    fallback_rows = re.findall(r"\{([^{}]+)\}", fallback_block.group(1)) if fallback_block else []
    parsed_fallbacks = []
    for row in fallback_rows:
        tokens = [token.strip() for token in row.split(",") if token.strip()]
        parsed_fallbacks.append([option_constants.get(token, token) for token in tokens])
    check("source_policy:fallback_matrix_exact",
          parsed_fallbacks == FALLBACKS,
          {"parsed": parsed_fallbacks, "expected": FALLBACKS})

    # ------------------------------------------------------------------
    # 3. APK badging / manifest xmltree / resources / configurations
    # ------------------------------------------------------------------
    badging = text_of([AAPT2, "dump", "badging", APK])
    write_evidence("badging.txt", badging)
    xmltree = text_of([AAPT2, "dump", "xmltree", "--file", "AndroidManifest.xml", APK])
    write_evidence("manifest-xmltree.txt", xmltree)
    resource_dump = text_of([AAPT2, "dump", "resources", APK])
    write_evidence("resources.txt", resource_dump)
    configurations_dump = text_of([AAPT2, "dump", "configurations", APK])
    write_evidence("configurations.txt", configurations_dump)

    package_match = re.search(
        r"^package: name='([^']+)' versionCode='([^']+)' versionName='([^']+)'", badging, re.M)
    check("badging:package", bool(package_match) and package_match.group(1) == PACKAGE,
          package_match.group(1) if package_match else None)
    check("badging:version",
          bool(package_match) and package_match.group(2) == VERSION_CODE
          and package_match.group(3) == VERSION_NAME,
          (package_match.group(2), package_match.group(3)) if package_match else None)
    check("badging:min_sdk_29", "minSdkVersion:'29'" in badging)
    check("badging:target_sdk_29", "targetSdkVersion:'29'" in badging)
    badging_permissions = re.findall(r"^uses-permission: name='([^']+)'", badging, re.M)
    check("badging:permissions_exact", badging_permissions == EXPECTED_PERMISSIONS, badging_permissions)
    check("badging:no_extra_permissions",
          badging.count("uses-permission:") == 2 and "uses-permission-sdk-23:" not in badging,
          [line for line in badging.splitlines() if "uses-permission" in line])
    check("badging:no_launcher_activity", "launchable-activity:" not in badging)
    badging_labels = {}
    for badging_config, locale_config in BADGING_LABEL_CONFIGS.items():
        pattern = (r"^application-label-%s:'([^']*)'$" % re.escape(badging_config)
                   if badging_config else r"^application-label:'([^']*)'$")
        match = re.search(pattern, badging, re.M)
        badging_labels[locale_config] = match.group(1) if match else None
    check("badging:localized_application_labels",
          all(badging_labels[config] == UI_STRINGS[config]["app_name"] for config in LOCALE_CONFIGS),
          badging_labels)
    badging_locales = re.search(r"^locales: (.*)$", badging, re.M)
    badging_locale_tokens = re.findall(r"'([^']+)'", badging_locales.group(1)) if badging_locales else []
    check("badging:six_locales_listed",
          set(["--_--", "en", "zh-CN", "zh-TW", "zh-HK", "zh-MO"]) <= set(badging_locale_tokens),
          badging_locale_tokens)

    # Manifest xmltree (compiled binary)
    check("manifest:package", 'A: package="%s"' % PACKAGE in xmltree)
    check("manifest:usesNonSdkApi_true", "usesNonSdkApi(0x0101058e)=true" in xmltree)
    check("manifest:version",
          "versionCode(0x0101021b)=%s" % VERSION_CODE in xmltree
          and 'versionName(0x0101021c)="%s"' % VERSION_NAME in xmltree)
    check("manifest:sdk_29",
          "minSdkVersion(0x0101020c)=29" in xmltree
          and "targetSdkVersion(0x01010270)=29" in xmltree)
    permission_nodes = re.findall(
        r'uses-permission \(line=\d+\)\n\s+A: http://schemas\.android\.com/apk/res/android:name'
        r'\(0x01010003\)="([^"]+)"', xmltree)
    check("manifest:permissions_exactly_two", permission_nodes == EXPECTED_PERMISSIONS, permission_nodes)
    check("manifest:no_shared_user_id", "sharedUserId" not in xmltree)
    check("manifest:no_launcher",
          "android.intent.category.LAUNCHER" not in xmltree and "E: intent-filter" not in xmltree)
    check("manifest:allowBackup_false", "allowBackup(0x01010280)=false" in xmltree)
    check("manifest:extractNativeLibs_false", "extractNativeLibs(0x010104ea)=false" in xmltree)
    activity_block = xmltree.split("E: activity", 1)[1] if "E: activity" in xmltree else ""
    check("manifest:activity_name", ('android:name(0x01010003)="%s"' % ACTIVITY) in activity_block,
          ACTIVITY)
    check("manifest:activity_exported_true", "exported(0x01010010)=true" in activity_block)
    check("manifest:activity_configChanges_locale_layoutDirection",
          "configChanges(0x0101001f)=0x00002004" in activity_block)
    check("manifest:activity_excludeFromRecents", "excludeFromRecents(0x01010017)=true" in activity_block)
    check("manifest:activity_launchMode_singleTop", "launchMode(0x0101001d)=1" in activity_block)
    check("manifest:no_debuggable", "debuggable(" not in xmltree)

    # Compiled strings/resources
    compiled = parse_resource_dump(resource_dump)
    compiled_strings = {name: configs for (rtype, name), configs in compiled.items() if rtype == "string"}
    expected_string_names = set(UI_NAMES) | set(LABEL_NAMES)
    check("resources:all_13_strings_compiled",
          expected_string_names <= set(compiled_strings),
          sorted(expected_string_names - set(compiled_strings)))
    for name, label, tag, config in OPTIONS:
        configs = compiled_strings.get(name, {})
        check("resources:native_label:" + name,
              configs.get("") == label and set(configs.keys()) == {""},
              {"compiled": configs, "expected": label, "tag": tag})
    check("resources:native_labels_keep_zhongguo",
          all(("中國" in compiled_strings.get(name, {}).get("", ""))
              for name in ("locale_zh_tw", "locale_zh_hk", "locale_zh_mo"))
          and "中国大陆" in compiled_strings.get("locale_zh_cn", {}).get("", ""),
          {name: compiled_strings.get(name, {}).get("", "") for name in LABEL_NAMES})
    ui_config_mismatches = {}
    for config in LOCALE_CONFIGS:
        mismatches = {}
        for name in UI_NAMES:
            actual = compiled_strings.get(name, {}).get(config)
            if actual != UI_STRINGS[config][name]:
                mismatches[name] = {"compiled": actual, "expected": UI_STRINGS[config][name]}
        ui_config_mismatches[config] = mismatches
    ui_config_names = {
        "": "resources:ui_ja_exact",
        "en": "resources:ui_en_exact",
        "zh-rCN": "resources:ui_zh_rCN_exact",
        "zh-rTW": "resources:ui_zh_rTW_exact",
        "zh-rHK": "resources:ui_zh_rHK_exact",
        "zh-rMO": "resources:ui_zh_rMO_exact",
    }
    for config, check_name in ui_config_names.items():
        check(check_name, not ui_config_mismatches[config], ui_config_mismatches[config])
    check("resources:ui_strings_present_in_all_six_configs",
          all(set(compiled_strings.get(name, {}).keys()) == set(LOCALE_CONFIGS) for name in UI_NAMES),
          {name: sorted(compiled_strings.get(name, {}).keys()) for name in UI_NAMES})
    check("resources:compiled_matches_source",
          all(compiled_strings.get(name, {}).get(config) == source_strings[config][name]["text"]
              for config in LOCALE_CONFIGS for name in source_strings[config]
              if name in compiled_strings),
          "all source strings equal compiled values")
    compiled_selected = {config: compiled_strings.get("selected", {}).get(config) for config in LOCALE_CONFIGS}
    check("resources:selected_markers_compiled",
          compiled_selected == {"": "選択中", "en": "Selected", "zh-rCN": "当前",
                                "zh-rTW": "目前", "zh-rHK": "目前", "zh-rMO": "目前"},
          compiled_selected)
    configurations = [line.strip() for line in configurations_dump.splitlines() if line.strip()]
    check("resources:all_configurations_compiled",
          set(["en", "zh-rCN", "zh-rTW", "zh-rHK", "zh-rMO"]) <= set(configurations),
          configurations)
    check("resources:no_unexpected_locale_configs",
          set(configurations) <= {"en", "zh-rCN", "zh-rTW", "zh-rHK", "zh-rMO"},
          configurations)
    check("resources:layouts_and_selector_present",
          ("layout/activity_locale_picker" in resource_dump
           and "layout/locale_item" in resource_dump
           and "drawable/list_selector" in resource_dump))
    REPORT.add_detail("option_order", {
        "index": [i + 1 for i in range(len(OPTIONS))],
        "labels": [item[1] for item in OPTIONS],
        "tags": [item[2] for item in OPTIONS],
        "fallbacks": FALLBACKS,
    })

    # ------------------------------------------------------------------
    # 4. Source static checks: detection, keys, reflection, layouts
    # ------------------------------------------------------------------
    check("source_policy:detect_script_and_country",
          all(token in locale_policy_src for token in
              ["locale.getScript()", "locale.getCountry()", '"Hant"', '"Hans"',
               '"TW"', '"HK"', '"MO"', "OPTION_ZH_TW", "OPTION_ZH_HK", "OPTION_ZH_MO"]))
    check("source_policy:script_decides_traditional_regions",
          bool(re.search(r'"Hant"\.equalsIgnoreCase\(script\)[\s\S]*?"HK"[\s\S]*?"MO"[\s\S]*?return OPTION_ZH_TW;',
                         locale_policy_src))
          and bool(re.search(r'"Hans"\.equalsIgnoreCase\(script\)[\s\S]*?return OPTION_ZH_CN;',
                             locale_policy_src)))
    check("source_activity:detect_config_default_locale",
          all(token in activity_src for token in
              ["getResources().getConfiguration().getLocales()",
               "LocaleList.getDefault()", "Locale.getDefault()",
               "LocalePolicy.DEFAULT_OPTION"]))
    check("source_activity:detection_skips_unsupported",
          "matchLocales" in activity_src and "matchOption(locales.get(i))" in activity_src)
    number_keys = ["KEYCODE_%d" % num for num in range(1, 7)]
    number_keys += ["KEYCODE_NUMPAD_%d" % num for num in range(1, 7)]
    check("source_activity:number_keys_1_to_6",
          all(("KeyEvent." + key) in activity_src for key in number_keys)
          and "optionForNumberKey" in activity_src,
          number_keys)
    check("source_activity:confirm_keys",
          all(("KeyEvent." + key) in activity_src for key in
              ["KEYCODE_DPAD_CENTER", "KEYCODE_ENTER", "KEYCODE_NUMPAD_ENTER", "KEYCODE_BUTTON_A"]))
    check("source_activity:onKeyDown_override",
          "public boolean onKeyDown(int keyCode, KeyEvent event)" in activity_src
          and "super.onKeyDown(keyCode, event)" in activity_src)
    check("source_activity:back_not_intercepted",
          "KEYCODE_BACK" not in activity_src and "onBackPressed" not in activity_src)
    check("source_activity:item_click_path",
          "onItemClick" in activity_src and "setOnItemClickListener" in activity_src
          and "onOptionClicked(position)" in activity_src)
    check("source_activity:repeat_events_ignored",
          "getRepeatCount() == 0" in activity_src)
    check("source_activity:reflection_only_hidden_api",
          'Class.forName("com.android.internal.app.LocalePicker")' in activity_src
          and 'getMethod("updateLocales", LocaleList.class)' in activity_src
          and "updateLocales.invoke(null, locales)" in activity_src
          and "import com.android.internal" not in activity_src
          and "com.android.internal.app.LocalePicker " not in activity_src
          and "com.android.internal.app.LocalePicker;" not in activity_src)
    check("source_activity:locale_list_forLanguageTags",
          "LocaleList.forLanguageTags(LocalePolicy.fallbackListFor(optionTag))" in activity_src)
    check("source_activity:selected_marker_localized",
          "selected.setText(R.string.selected)" in activity_src
          and "selected.setVisibility(isCurrent ? View.VISIBLE : View.INVISIBLE)" in activity_src
          and "selected.setTextLocale(uiLocales.get(0))" in activity_src)
    check("source_activity:option_label_text_locale",
          "name.setTextLocale(Locale.forLanguageTag(option.tag))" in activity_src
          and "index.setText(String.valueOf(position + 1))" in activity_src)
    check("source_activity:no_extra_privileged_apis",
          all(token not in activity_code for token in
              ["WRITE_SECURE_SETTINGS", "android.permission.REBOOT", "sharedUserId",
               "android.uid.system"]) and
          all(token not in policy_code for token in ["android.permission", "sharedUserId"]))
    check("source_activity:optimistic_ui_and_delayed_refresh",
          "mCurrentOption = option.tag;" in activity_src
          and "postDelayed(mRefreshRunnable, 350L)" in activity_src
          and "onConfigurationChanged" in activity_src)
    check("source_activity:logs_for_device_verification",
          'TAG = "Kyf42Locale"' in activity_src and "onCreate pkg=" in activity_src
          and "Locale change requested:" in activity_src
          and "Locale change FAILED for" in activity_src)

    activity_layout = (SRC / "res" / "layout" / "activity_locale_picker.xml").read_text(encoding="utf-8")
    item_layout = (SRC / "res" / "layout" / "locale_item.xml").read_text(encoding="utf-8")
    selector = (SRC / "res" / "drawable" / "list_selector.xml").read_text(encoding="utf-8")
    check("source_layout:list_focusable_and_scrollable",
          all(token in activity_layout for token in
              ['android:id="@+id/locale_list"', 'android:focusable="true"',
               'android:focusableInTouchMode="true"', 'android:choiceMode="singleChoice"',
               'android:listSelector="@drawable/list_selector"',
               'android:fadeScrollbars="false"', 'android:layout_weight="1"']))
    check("source_layout:compact_six_rows",
          'android:minHeight="58dp"' in item_layout
          and 'android:textSize="20sp"' in item_layout
          and 'android:maxLines="2"' in item_layout
          and 'android:id="@+id/locale_index"' in item_layout
          and 'android:id="@+id/locale_name"' in item_layout
          and 'android:id="@+id/locale_selected"' in item_layout)
    check("source_layout:focus_highlight_selector",
          'android:state_focused="true"' in selector
          and 'android:state_pressed="true"' in selector
          and "#FFB3E5FC" in selector and "#FF0288D1" in selector)
    check("source_layout:hint_view_present", 'android:id="@+id/locale_hint"' in activity_layout)
    check("source_tests:test_file_exists",
          (SRC / "tests" / "org" / "kyf42" / "locale" / "LocalePolicyTest.java").is_file())

    # ------------------------------------------------------------------
    # 5. Dex checks
    # ------------------------------------------------------------------
    tmp = Path(tempfile.mkdtemp(prefix="verify-", dir=str(BUILD)))
    try:
        with zipfile.ZipFile(APK, "r") as zf:
            dex_bytes = zf.read("classes.dex")
        dex_path = tmp / "classes.dex"
        dex_path.write_bytes(dex_bytes)
        dex_dump = text_of([DEXDUMP, "-d", dex_path])
        write_evidence("dexdump.txt", dex_dump)
        classes = re.findall(r"Class descriptor  : '([^']+)'", dex_dump)
        check("dex:classes_present",
              {"Lorg/kyf42/locale/LocalePickerActivity;",
               "Lorg/kyf42/locale/LocalePolicy;",
               "Lorg/kyf42/locale/R;",
               "Lorg/kyf42/locale/R$string;"} <= set(classes),
              sorted(set(classes)))
        check("dex:no_compile_time_hidden_type",
              "Lcom/android/internal/app/LocalePicker;" not in dex_dump)
        check("dex:reflection_class_and_method_strings",
              '"com.android.internal.app.LocalePicker"' in dex_dump
              and '"updateLocales"' in dex_dump,
              {"class": "com.android.internal.app.LocalePicker", "method": "updateLocales"})
        check("dex:reflection_calls",
              "Ljava/lang/Class;.forName:(Ljava/lang/String;)Ljava/lang/Class;" in dex_dump
              and "Ljava/lang/Class;.getMethod:" in dex_dump
              and "Ljava/lang/reflect/Method;.invoke:" in dex_dump)
        check("dex:locale_list_forLanguageTags",
              "Landroid/os/LocaleList;.forLanguageTags:(Ljava/lang/String;)Landroid/os/LocaleList;" in dex_dump)
        check("dex:locale_list_getDefault",
              "Landroid/os/LocaleList;.getDefault:()Landroid/os/LocaleList;" in dex_dump)
        check("dex:script_and_country_calls",
              "Ljava/util/Locale;.getScript:()Ljava/lang/String;" in dex_dump
              and "Ljava/util/Locale;.getCountry:()Ljava/lang/String;" in dex_dump)
        check("dex:text_locale_and_selected_marker",
              "Landroid/widget/TextView;.setTextLocale:(Ljava/util/Locale;)V" in dex_dump
              and "Landroid/widget/TextView;.setVisibility:(I)V" in dex_dump)
        check("dex:onKeyDown_method",
              "org.kyf42.locale.LocalePickerActivity.onKeyDown:(ILandroid/view/KeyEvent;)Z" in dex_dump)
        check("dex:lifecycle_methods",
              all(method in dex_dump for method in [
                  "org.kyf42.locale.LocalePickerActivity.onConfigurationChanged:(Landroid/content/res/Configuration;)V",
                  "org.kyf42.locale.LocalePickerActivity.onWindowFocusChanged:(Z)V",
                  "org.kyf42.locale.LocalePickerActivity.onResume:()V",
                  "org.kyf42.locale.LocalePickerActivity.onDestroy:()V",
              ]))
        check("dex:policy_methods",
              all(method in dex_dump for method in [
                  "org.kyf42.locale.LocalePolicy.matchOption:(Ljava/util/Locale;)Ljava/lang/String;",
                  "org.kyf42.locale.LocalePolicy.fallbackListFor:(Ljava/lang/String;)Ljava/lang/String;",
                  "org.kyf42.locale.LocalePolicy.detectOption:(Ljava/util/List;)Ljava/lang/String;",
              ]))
        tags_in_dex = {tag: ('"%s"' % tag) in dex_dump for tag in OPTION_TAGS}
        check("dex:six_locale_tags", all(tags_in_dex.values()), tags_in_dex)
        check("dex:no_shared_uid", "android.uid.system" not in dex_dump)
        check("dex:no_debug_or_test_strings",
              all(token not in dex_dump for token in
                  ["android.permission.REBOOT", "android.permission.WRITE_SECURE_SETTINGS"]))

        # ------------------------------------------------------------------
        # 6. Signature / alignment / zip structure
        # ------------------------------------------------------------------
        sig = sig_info(APK, evidence_name="apksigner-verify.txt")
        sig23 = sig_info(APK, min_sdk=23, evidence_name="apksigner-verify-min23.txt")
        check("signature:verifies", sig["verifies"] and sig["returncode"] == 0)
        check("signature:v2", sig["v2"])
        check("signature:v3_disabled", sig["v3"] is False and sig["v4"] is False)
        check("signature:v1_valid_min_sdk_23", sig23["verifies"] and sig23["v1"])
        check("signature:cert_dn", sig["cert_dn"] == PROJECT_CERT_DN, sig["cert_dn"])
        check("signature:cert_sha256_is_project_key",
              sig["cert_sha256"] == PROJECT_CERT_SHA256, sig["cert_sha256"])
        v3_sig = sig_info(V3_ARCHIVE) if V3_ARCHIVE.is_file() else {}
        check("signature:same_cert_as_v3_archive",
              v3_sig.get("cert_sha256") == PROJECT_CERT_SHA256,
              {"v3": v3_sig.get("cert_sha256"), "v4": sig["cert_sha256"]})
        rro_sig = sig_info(RRO_APK) if RRO_APK.is_file() else {}
        check("signature:same_cert_as_rro",
              rro_sig.get("cert_sha256") == PROJECT_CERT_SHA256,
              {"rro": rro_sig.get("cert_sha256"), "v4": sig["cert_sha256"]})
        nfp_sig = sig_info(NFP_APK) if NFP_APK.is_file() else {}
        check("signature:not_platform_cert",
              nfp_sig.get("cert_sha256") == NFP_CERT_SHA256
              and sig["cert_sha256"] != nfp_sig.get("cert_sha256"),
              {"picker": sig["cert_sha256"], "nfp_platform": nfp_sig.get("cert_sha256")})
        zipalign4 = run([ZIPALIGN, "-c", "-v", "4", APK])
        zipalign_p = run([ZIPALIGN, "-c", "-p", "-v", "4", APK])
        write_evidence("zipalign.txt",
                       "$ zipalign -c -v 4\n" + zipalign4.stdout + zipalign4.stderr +
                       "\n$ zipalign -c -p -v 4\n" + zipalign_p.stdout + zipalign_p.stderr)
        check("signature:zipalign_4", zipalign4.returncode == 0,
              (zipalign4.stdout + zipalign4.stderr)[-500:])
        check("signature:zipalign_page_4", zipalign_p.returncode == 0,
              (zipalign_p.stdout + zipalign_p.stderr)[-500:])

        with zipfile.ZipFile(APK, "r") as zf:
            infos = zf.infolist()
            names = [info.filename for info in infos]
            bad_crc = zf.testzip()
            arsc_stored = next((info.compress_type == zipfile.ZIP_STORED
                                for info in infos if info.filename == "resources.arsc"), False)
            timestamps = {info.filename: info.date_time for info in infos}
        check("apk:entries_exact", sorted(names) == sorted(EXPECTED_ENTRIES),
              {"actual": names, "expected": EXPECTED_ENTRIES})
        check("apk:zip_integrity", bad_crc is None, bad_crc)
        check("apk:single_classes_dex",
              sum(1 for name in names if name.startswith("classes") and name.endswith(".dex")) == 1
              and "classes.dex" in names)
        check("apk:no_native_libs", not any(name.startswith("lib/") for name in names))
        check("apk:resources_arsc_stored", arsc_stored)
        check("apk:all_entries_fixed_timestamp",
              all(ts == FIXED_ZIP_TIME for ts in timestamps.values()),
              {name: ts for name, ts in timestamps.items() if ts != FIXED_ZIP_TIME})
        check("apk:v1_meta_inf_present",
              {"META-INF/MANIFEST.MF", "META-INF/KYF42ZH.SF", "META-INF/KYF42ZH.RSA"} <= set(names))

        # ------------------------------------------------------------------
        # 7. aapt2 compile/link re-run from source
        # ------------------------------------------------------------------
        aapt_tmp = tmp / "aapt"
        aapt_tmp.mkdir()
        (aapt_tmp / "gen").mkdir()
        compile_proc = run([AAPT2, "compile", "--dir", SRC / "res", "-o", aapt_tmp / "compiled.zip"])
        check("build:aapt2_compile_ok", compile_proc.returncode == 0 and
              (aapt_tmp / "compiled.zip").is_file(),
              {"returncode": compile_proc.returncode, "stderr": compile_proc.stderr[-800:]})
        link_proc = run([AAPT2, "link",
                         "-o", aapt_tmp / "resources.apk",
                         "--manifest", SRC / "AndroidManifest.xml",
                         "-R", aapt_tmp / "compiled.zip",
                         "--auto-add-overlay",
                         "--java", aapt_tmp / "gen",
                         "-I", ANDROID_JAR,
                         "--min-sdk-version", "29",
                         "--target-sdk-version", "29"])
        relinked_r = aapt_tmp / "gen" / "org" / "kyf42" / "locale" / "R.java"
        check("build:aapt2_link_ok", link_proc.returncode == 0 and
              (aapt_tmp / "resources.apk").is_file() and relinked_r.is_file(),
              {"returncode": link_proc.returncode, "stderr": link_proc.stderr[-800:]})
        r_text = relinked_r.read_text(encoding="utf-8") if relinked_r.is_file() else ""
        check("build:r_java_contains_all_strings",
              all(re.search(r"\bint\s+%s\s*=" % re.escape(name), r_text)
                  for name in expected_string_names),
              sorted(name for name in expected_string_names
                     if not re.search(r"\bint\s+%s\s*=" % re.escape(name), r_text)))
        if (BUILD / "intermediate" / "resources.apk").is_file():
            inter_res = BUILD / "intermediate" / "resources.apk"
            inter_r = BUILD / "intermediate" / "gen" / "org" / "kyf42" / "locale" / "R.java"
            check("build:aapt2_link_reproducible",
                  sha256(inter_res) == sha256(aapt_tmp / "resources.apk")
                  and inter_r.is_file() and inter_r.read_text(encoding="utf-8") == r_text,
                  {"intermediate": sha256(inter_res),
                   "relinked": sha256(aapt_tmp / "resources.apk")})
        else:
            REPORT.warn("intermediate resources.apk not kept; skipped link-reproducibility comparison")
        relinked_dump = text_of([AAPT2, "dump", "resources", aapt_tmp / "resources.apk"])
        relinked_strings = {name: configs
                            for (rtype, name), configs in parse_resource_dump(relinked_dump).items()
                            if rtype == "string"}
        check("build:relinked_resources_match_apk",
              all(relinked_strings.get(name, {}).get(config) == compiled_strings.get(name, {}).get(config)
                  for config in LOCALE_CONFIGS for name in expected_string_names))

        # ------------------------------------------------------------------
        # 8. JVM unit tests for LocalePolicy
        # ------------------------------------------------------------------
        jvm_classes = tmp / "jvm" / "classes"
        jvm_classes.mkdir(parents=True)
        jvm_sources = [
            SRC / "src" / "org" / "kyf42" / "locale" / "LocalePolicy.java",
            SRC / "tests" / "org" / "kyf42" / "locale" / "LocalePolicyTest.java",
        ]
        javac_proc = run([JAVAC, "-source", "8", "-target", "8", "-encoding", "UTF-8",
                          "-Xlint:-options", "-d", jvm_classes] + jvm_sources)
        check("jvm:compile", javac_proc.returncode == 0 and
              (jvm_classes / "org" / "kyf42" / "locale" / "LocalePolicyTest.class").is_file(),
              {"returncode": javac_proc.returncode, "stderr": javac_proc.stderr[-800:]})
        jvm_proc = run([JAVA, "-cp", jvm_classes, "org.kyf42.locale.LocalePolicyTest"])
        jvm_output = jvm_proc.stdout + jvm_proc.stderr
        write_evidence("jvm-tests.txt", jvm_output)
        summary_match = re.search(r"JVM_TEST_SUMMARY (\{.*\})", jvm_output)
        summary = json.loads(summary_match.group(1)) if summary_match else {}
        passed_lines = re.findall(r"^PASS (\w+)$", jvm_output, re.M)
        failed_lines = re.findall(r"^FAIL (\w+)$", jvm_output, re.M)
        check("jvm:run_pass", jvm_proc.returncode == 0 and summary.get("failures") == 0 and not failed_lines,
              {"returncode": jvm_proc.returncode, "failed": failed_lines,
               "summary": summary})
        check("jvm:summary_counts",
              summary.get("tests") == len(passed_lines) and summary.get("tests", 0) >= 15
              and summary.get("assertions", 0) >= 220,
              summary)
        check("jvm:all_tests_passed", len(passed_lines) == summary.get("tests") and not failed_lines,
              passed_lines)
        REPORT.add_detail("jvm_tests", {"summary": summary, "passed": passed_lines})

        # ------------------------------------------------------------------
        # 9. Compatibility with unchanged v3 integration contract
        # ------------------------------------------------------------------
        if RRO_APK.is_file():
            rro_tree = text_of([AAPT2, "dump", "xmltree", "--file",
                                "res/xml/language_and_input.xml", RRO_APK])
            rro_badging = text_of([AAPT2, "dump", "badging", RRO_APK])
            write_evidence("rro-integration.txt", rro_tree + "\n" + rro_badging)
            check("compat:rro_targets_picker_package",
                  'targetPackage(0x01010021)="%s"' % PACKAGE in rro_tree)
            check("compat:rro_targets_picker_activity",
                  'targetClass(0x0101002f)="%s"' % ACTIVITY in rro_tree)
            check("compat:rro_still_targets_nfp",
                  "overlay: targetPackage='jp.kyocera.settings.nfp'" in rro_badging)
        else:
            check("compat:rro_present", False, str(RRO_APK))

        if ALLOWLIST.is_file():
            allow_root = ET.parse(str(ALLOWLIST)).getroot()
            allow_entries = {}
            for entry in allow_root.findall("privapp-permissions"):
                allow_entries[entry.get("package")] = [
                    permission.get("name") for permission in entry.findall("permission")]
            allowed = allow_entries.get(PACKAGE, [])
            check("compat:privapp_allowlist_package", PACKAGE in allow_entries, sorted(allow_entries))
            check("compat:privapp_allowlist_covers_requested_permissions",
                  set(EXPECTED_PERMISSIONS) <= set(allowed), allowed)
            check("compat:privapp_allowlist_has_change_configuration",
                  "android.permission.CHANGE_CONFIGURATION" in allowed)
            REPORT.add_detail("allowlist", {"path": str(ALLOWLIST.relative_to(WORK)),
                                           "package": PACKAGE, "permissions": allowed})
        else:
            check("compat:privapp_allowlist_present", False, str(ALLOWLIST))

        if HIDDENAPI.is_file():
            hidden_root = ET.parse(str(HIDDENAPI)).getroot()
            hidden_pkgs = [e.get("package") for e in hidden_root.findall("hidden-api-whitelisted-app")]
            check("compat:hiddenapi_whitelist_package", PACKAGE in hidden_pkgs, hidden_pkgs)
            REPORT.add_detail("hiddenapi_whitelist", {"path": str(HIDDENAPI.relative_to(WORK)),
                                                      "packages": hidden_pkgs})
        else:
            check("compat:hiddenapi_whitelist_present", False, str(HIDDENAPI))

        if V3_ARCHIVE.is_file():
            check("compat:v3_archive_untouched", sha256(V3_ARCHIVE) == V3_ARCHIVE_SHA256,
                  sha256(V3_ARCHIVE))
        else:
            check("compat:v3_archive_present", False, str(V3_ARCHIVE))

        if PACKAGES_CSV.is_file():
            stock_packages = PACKAGES_CSV.read_text(encoding="utf-8", errors="replace")
            check("compat:package_not_in_stock_image", ("%s," % PACKAGE) not in stock_packages)
        else:
            REPORT.warn("report/packages.csv missing; skipped stock-package check")

        if HELPER_APPS.is_file():
            helper_data = json.loads(HELPER_APPS.read_text(encoding="utf-8"))
            locale_entry = helper_data.get("locale-picker", {})
            recorded_sha = locale_entry.get("sha256")
            if recorded_sha == apk_sha:
                REPORT.add_detail("helper_apps_json",
                                  {"status": "updated", "sha256": recorded_sha})
            else:
                REPORT.warn(
                    "report/helper-apps.json is not modified by this task (outside write scope) "
                    "and still records the v3 locale-picker sha256 %s (size %s); Lead must refresh "
                    "it to the v4 sha256 %s (size %d)." % (
                        recorded_sha, locale_entry.get("size"), apk_sha, apk_size))
                REPORT.add_detail("helper_apps_json",
                                  {"status": "stale-not-modified-by-scope",
                                   "recorded_sha256": recorded_sha,
                                   "recorded_size": locale_entry.get("size"),
                                   "v4_sha256": apk_sha, "v4_size": apk_size})
        else:
            REPORT.warn("report/helper-apps.json missing; skipped index check")

        integration_json = WORK / "report" / "locale-picker-integration.json"
        if integration_json.is_file():
            try:
                integration = json.loads(integration_json.read_text(encoding="utf-8"))
                integration_sha = integration.get("sha256")
                integration_size = integration.get("size")
                if integration_sha != apk_sha:
                    REPORT.warn(
                        "report/locale-picker-integration.json is not modified by this task "
                        "(outside write scope) and still records the v3 locale-picker sha256 %s "
                        "(size %s); Lead must refresh it (and any packaging copy) to the v4 "
                        "sha256 %s (size %d)." % (
                            integration_sha, integration_size, apk_sha, apk_size))
                REPORT.add_detail("locale_picker_integration_json",
                                  {"status": "updated" if integration_sha == apk_sha
                                   else "stale-not-modified-by-scope",
                                   "recorded_sha256": integration_sha,
                                   "recorded_size": integration_size,
                                   "v4_sha256": apk_sha, "v4_size": apk_size})
            except Exception as exc:  # pragma: no cover - defensive
                REPORT.warn("could not parse report/locale-picker-integration.json: %s" % exc)

        # Build-info/reproducibility consistency
        if BUILD_INFO.is_file():
            info = json.loads(BUILD_INFO.read_text(encoding="utf-8"))
            main_info = info.get("outputs", {}).get("main", {})
            copy_info = info.get("outputs", {}).get("v4_copy", {})
            check("repro:build_info_apk_sha",
                  main_info.get("sha256") == apk_sha and main_info.get("size") == apk_size,
                  {"recorded": main_info, "actual": {"sha256": apk_sha, "size": apk_size}})
            check("repro:build_info_v4_copy_sha",
                  copy_info.get("sha256") == apk_sha)
            stale_sources = []
            for rel, recorded in info.get("source_sha256", {}).items():
                path = WORK / rel
                if not path.is_file() or sha256(path) != recorded:
                    stale_sources.append(rel)
            script_recorded = info.get("build_script_sha256")
            if script_recorded != sha256(BUILD_SCRIPT):
                stale_sources.append(str(BUILD_SCRIPT.relative_to(WORK)))
            check("repro:build_info_sources_current", not stale_sources, stale_sources)
            reproducibility = info.get("reproducibility", {})
            check("repro:build_info_declares_pinned_timestamps",
                  reproducibility.get("fixed_zip_timestamp") == "1980-01-01T00:00:00"
                  and reproducibility.get("tz") == "UTC",
                  reproducibility)
            REPORT.add_detail("build_info", {
                "built_at_utc": info.get("built_at_utc"),
                "toolchain": info.get("toolchain", {}),
                "source_count": len(info.get("source_sha256", {})),
            })
        else:
            REPORT.warn("build-info.json missing; skipped build-info consistency checks")

        if any(name.startswith("repro:") for name in REPORT.checks):
            pass
        evidence_repro = EVIDENCE / "reproducibility.txt"
        if evidence_repro.is_file():
            check("repro:two_builds_identical_evidence",
                  "IDENTICAL" in evidence_repro.read_text(encoding="utf-8"),
                  str(evidence_repro.relative_to(WORK)))

        REPORT.add_detail("architecture", {
            "options": [{"index": i + 1, "label": item[1], "tag": item[2],
                         "fallback": FALLBACKS[i]}
                        for i, item in enumerate(OPTIONS)],
            "detection": "script first (Hant -> HK/MO/TW, Hans -> CN), then region (TW/HK/MO/CN), then zh-Hans-CN, unsupported skipped, final default ja-JP",
            "hidden_api": "com.android.internal.app.LocalePicker.updateLocales(LocaleList) via reflection",
            "keys": "D-pad up/down (ListView), Center/Enter/NumpadEnter/ButtonA confirm, number keys 1-6 direct, Back = system finish",
        })
        REPORT.add_detail("artifacts", {
            "apk": {"path": str(APK.relative_to(WORK)) if str(APK).startswith(str(WORK)) else str(APK),
                    "size": apk_size, "sha256": apk_sha},
            "v4_copy": {"path": str(V4_COPY.relative_to(WORK)) if V4_COPY.is_file() else None,
                        "size": V4_COPY.stat().st_size if V4_COPY.is_file() else None,
                        "sha256": sha256(V4_COPY) if V4_COPY.is_file() else None},
            "v3_archive": {"path": str(V3_ARCHIVE.relative_to(WORK)),
                           "sha256": sha256(V3_ARCHIVE) if V3_ARCHIVE.is_file() else None},
            "rro": {"path": str(RRO_APK.relative_to(WORK)),
                    "sha256": sha256(RRO_APK) if RRO_APK.is_file() else None},
        })
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # ------------------------------------------------------------------
    # 10. Result JSON + console summary
    # ------------------------------------------------------------------
    checks = REPORT.checks
    passed = sum(1 for value in checks.values() if value)
    result = {
        "schema": "kyf42-locale-picker-v4-verification",
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "result": "PASS" if not REPORT.failures else "FAIL",
        "summary": {
            "total_checks": len(checks),
            "passed": passed,
            "failed": len(REPORT.failures),
            "groups": group_counts(checks),
        },
        "failures": REPORT.failures,
        "warnings": REPORT.warnings,
        "checks": checks,
        "details": REPORT.details,
    }
    VERIFICATION.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8")
    write_evidence("verification-summary.txt",
                   "result=%s total=%d passed=%d failed=%d\n" % (
                       result["result"], len(checks), passed, len(REPORT.failures))
                   + "\n".join("%s %s" % ("PASS" if ok else "FAIL", name)
                               for name, ok in checks.items()) + "\n")

    print("==== KYF42 locale-picker-v4 static verification: %s ====" % result["result"])
    groups = result["summary"]["groups"]
    print("groups: " + ", ".join("%s %d/%d" % (
        key, groups[key]["pass"], groups[key]["pass"] + groups[key]["fail"])
        for key in sorted(groups)))
    for name, ok in checks.items():
        if not ok:
            print("  FAIL %s" % name)
    for warning in REPORT.warnings:
        print("  WARN %s" % warning)
    print("checks: %d/%d PASS" % (passed, len(checks)))
    print("APK   : %s (%d bytes) sha256=%s" % (
        APK, apk_size, apk_sha))
    print("cert  : %s" % sig.get("cert_sha256"))
    return 0 if not REPORT.failures else 1


if __name__ == "__main__":
    sys.exit(main())
