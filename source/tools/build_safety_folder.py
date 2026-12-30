#!/usr/bin/env python3
"""Build the KYF42 Security-folder helper APK (org.kyf42.safetyfolder).

The stock AfpSecondLauncher.SafetyActivity hard-codes seven entries
(Disaster, Mamoru, plus five au apps).  AfpHome's level2_list.xml safety entry
is overlaid to point at SafetyFolderActivity instead; the helper shows only:

  1. 灾害预警 (jp.kyocera.afp2ndlauncher.DisasterActivity)
  2. 数据备份与恢复 (com.kddi.android.mamoru.LaunchActivity)

No original APK is modified or resigned.  Output goes to out/helpers/ and is
indexed in report/helper-apps.json for build_images.py to install into
/product/app/Kyf42SafetyFolder/.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile

WORK = "/Users/vhenss/Downloads/kyf42_full3814kaihatsu/35Garaho-work"
BT = os.path.expanduser("~/Library/Android/sdk/build-tools/36.0.0")
ANDROID_JAR = os.path.expanduser("~/Library/Android/sdk/platforms/android-29/android.jar")
JAVA_HOME = "/Applications/Android Studio.app/Contents/jbr/Contents/Home"
AAPT2 = os.path.join(BT, "aapt2")
APKSIGNER = os.path.join(BT, "apksigner")
ZIPALIGN = os.path.join(BT, "zipalign")
D8 = os.path.join(BT, "d8")
JAVAC = os.path.join(JAVA_HOME, "bin", "javac")
ENV = dict(os.environ, JAVA_HOME=JAVA_HOME,
           PATH=JAVA_HOME + "/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin")

SRC = os.path.join(WORK, "helpers", "safety-folder")
BUILD = os.path.join(WORK, "work", "build", "helpers", "safety-folder")
OUT_DIR = os.path.join(WORK, "out", "helpers")
OUT_APK = os.path.join(OUT_DIR, "Kyf42SafetyFolder.apk")
INDEX = os.path.join(WORK, "report", "helper-apps.json")

KEYSTORE = os.path.join(WORK, "tools", "keys", "kyf42-overlay.jks")
KS_PASS = "kyf42overlay"
KEY_ALIAS = "kyf42zh"


def run(cmd, check=True):
    p = subprocess.run(cmd, capture_output=True, text=True, env=ENV, timeout=600)
    if check and p.returncode != 0:
        raise RuntimeError("CMD FAILED: %s\nSTDOUT:\n%s\nSTDERR:\n%s" % (
            " ".join(cmd), p.stdout[-3000:], p.stderr[-3000:]))
    return p


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def add_dex(apk_in, dex, apk_out):
    with zipfile.ZipFile(apk_in, "r") as zin, zipfile.ZipFile(apk_out, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            zout.writestr(item, data)
        zout.write(dex, "classes.dex")


def main():
    if os.path.isdir(BUILD):
        shutil.rmtree(BUILD)
    for d in ("compiled", "gen", "classes", "dex"):
        os.makedirs(os.path.join(BUILD, d), exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)

    compiled = os.path.join(BUILD, "compiled", "res.zip")
    run([AAPT2, "compile", "--dir", os.path.join(SRC, "res"), "-o", compiled])
    unsigned = os.path.join(BUILD, "unsigned.apk")
    run([AAPT2, "link", "-o", unsigned,
         "--manifest", os.path.join(SRC, "AndroidManifest.xml"),
         "-R", compiled, "--auto-add-overlay",
         "-I", ANDROID_JAR,
         "--min-sdk-version", "29", "--target-sdk-version", "29",
         "--java", os.path.join(BUILD, "gen")])
    r_java = os.path.join(BUILD, "gen", "org", "kyf42", "safetyfolder", "R.java")
    assert os.path.isfile(r_java), "R.java not generated"
    sources = [os.path.join(SRC, "src", "org", "kyf42", "safetyfolder", "SafetyFolderActivity.java"), r_java]
    classes = os.path.join(BUILD, "classes")
    run([JAVAC, "-source", "8", "-target", "8", "-encoding", "UTF-8", "-Xlint:-options",
         "-classpath", ANDROID_JAR, "-d", classes] + sources)
    dex_dir = os.path.join(BUILD, "dex")
    # D8 only dexes explicitly supplied class files; passing only the outer
    # Activity dropped SafetyFolderActivity$Entry / $FolderAdapter / $1, which
    # made the installed helper crash with NoClassDefFoundError at runtime.
    class_files = sorted(str(p) for p in __import__("pathlib").Path(classes).rglob("*.class"))
    if not class_files:
        raise SystemExit("no compiled classes for safety-folder")
    run([D8, "--min-api", "29", "--lib", ANDROID_JAR, "--output", dex_dir] + class_files)
    dex = os.path.join(dex_dir, "classes.dex")
    assert os.path.isfile(dex), "d8 did not produce classes.dex"
    with_dex = os.path.join(BUILD, "with_dex.apk")
    add_dex(unsigned, dex, with_dex)
    aligned = os.path.join(BUILD, "aligned.apk")
    run([ZIPALIGN, "-f", "-p", "4", with_dex, aligned])
    signed = os.path.join(BUILD, "signed.apk")
    run([APKSIGNER, "sign", "--ks", KEYSTORE, "--ks-pass", "pass:" + KS_PASS,
         "--key-pass", "pass:" + KS_PASS, "--ks-key-alias", KEY_ALIAS,
         "--v1-signing-enabled", "true", "--v2-signing-enabled", "true",
         "--v3-signing-enabled", "false", "--out", signed, aligned])
    shutil.copyfile(signed, OUT_APK)

    ver = run([APKSIGNER, "verify", "--verbose", "--print-certs", OUT_APK], check=False)
    verified = "Verifies" in (ver.stdout + ver.stderr)
    badging = run([AAPT2, "dump", "badging", OUT_APK]).stdout
    manifest_tree = run([AAPT2, "dump", "xmltree", "--file", "AndroidManifest.xml", OUT_APK]).stdout
    resources = run([AAPT2, "dump", "resources", OUT_APK]).stdout
    dex_dump = run([os.path.join(BT, "dexdump"), "-d", OUT_APK], check=False).stdout
    # dexdump can read classes.dex from an APK? if not, dump the dex directly
    if "SafetyFolderActivity" not in dex_dump:
        dex_dump = run([os.path.join(BT, "dexdump"), "-d", dex], check=False).stdout
    checks = {
        "verified": verified,
        "package_ok": "package: name='org.kyf42.safetyfolder'" in badging,
        "min_sdk_29": "minSdkVersion(0x0101020c)=29" in manifest_tree,
        "target_sdk_29": "targetSdkVersion(0x01010270)=29" in manifest_tree,
        "no_launcher_activity": "launchable-activity:" not in badging,
        "activity_exported": "exported(0x01010010)=true" in manifest_tree,
        "activity_component": "org.kyf42.safetyfolder.SafetyFolderActivity" in manifest_tree,
        "disaster_string_zh": "灾害预警" in resources,
        "backup_string_zh": "数据备份与恢复" in resources,
        "disaster_component_const": "jp.kyocera.afp2ndlauncher.activity.DisasterActivity" in dex_dump,
        "backup_component_const": "com.kddi.android.mamoru.activities.LaunchActivity" in dex_dump,
        "has_classes_dex": zipfile.ZipFile(OUT_APK).read("classes.dex")[:4] == b"dex\n",
        "inner_entry_class": "SafetyFolderActivity$Entry" in dex_dump,
        "inner_adapter_class": "SafetyFolderActivity$FolderAdapter" in dex_dump,
        "inner_listener_class": "SafetyFolderActivity$1" in dex_dump,
    }
    entry = {
        "name": "safety-folder",
        "status": "ok" if all(checks.values()) else "needs_review",
        "package": "org.kyf42.safetyfolder",
        "apk": os.path.relpath(OUT_APK, WORK),
        "sha256": sha256(OUT_APK),
        "size": os.path.getsize(OUT_APK),
        "partition": "product",
        "fs_dir": "/app/Kyf42SafetyFolder",
        "fs_apk": "/app/Kyf42SafetyFolder/Kyf42SafetyFolder.apk",
        "mode_dir": "040755",
        "mode_apk": "0100644",
        "selinux": "system_file",
        "purpose": "安全文件夹两入口（灾害预警/数据备份与恢复）；由 AfpHome RRO level2_list.xml 调用；无 LAUNCHER 图标；不改原厂 APK",
        "checks": checks,
        "all_checks": all(checks.values()),
        "requires_device_verification": True,
    }
    old = {}
    if os.path.isfile(INDEX):
        try:
            old = json.load(open(INDEX))
        except Exception:
            old = {}
    old["safety-folder"] = entry
    json.dump(old, open(INDEX, "w"), ensure_ascii=False, indent=1)
    json.dump(entry, open(os.path.join(WORK, "report", "safety-folder-build.json"), "w"), ensure_ascii=False, indent=1)
    print("safety-folder:", entry["status"], OUT_APK, entry["size"], "B", entry["sha256"])
    for k, v in checks.items():
        if not v:
            print("  CHECK FAILED:", k)
    if entry["status"] != "ok":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
