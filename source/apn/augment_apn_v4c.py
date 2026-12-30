#!/usr/bin/env python3
"""Expand the KYF42 merged APN list to a broad multi-region "强化 APN 库".

Base: work/analysis/apn-v4/apns-conf.v4-base112.xml (the 112-entry V1 base:
27 stock au + 63 CN + 22 curated JP/HK/MO extras).  The base prefix is kept
byte-identical; new entries are appended before </apns>.

Coverage (technical MCCs):
  440/441 日本
  450     韩国
  452     越南
  454     中国香港特别行政区
  455     中国澳门特别行政区
  466     中国台湾地区
  460     中国大陆
  525     新加坡
  502     马来西亚
  520     泰国

Sources: AOSP main + AOSP Android 15/10/device-sample + LineageOS 22.1
apns-full-conf (all retained under refs/), plus documented operator APNs
(Y!mobile v6, Soracom, Circles.Life, Tune Talk, HKBN) and operator-alias MNCs
(KDDI/au, SoftBank, KT, SKT, CSL, SmarTone Macau, T Star, StarHub, SingTel,
M1, Celcom/Tune Talk/Altel, TOT/NT Mobile).  Deduplication uses a technical
signature (mcc, mnc, apn, type, user, password, proxy/port, mms*, authtype,
protocol/roaming, mvno*), normalized type tokens (xcap removed because this
Android 10 framework lacks TYPE_XCAP), and gid trailing-F normalization.
"""
import collections
import hashlib
import json
import os
import re
import shutil
import xml.etree.ElementTree as ET
from xml.sax.saxutils import quoteattr

WORK = "/Users/vhenss/Downloads/kyf42_full3814kaihatsu/35Garaho-work"
BASE = os.path.join(WORK, "work/analysis/apn-v4/apns-conf.v4-base112.xml")
REFS = os.path.join(WORK, "work/analysis/apn-v4/refs")
OUT = os.path.join(WORK, "out/modules-v4/apns-conf.xml")
REPORT = os.path.join(WORK, "work/analysis/apn-v4/apn-expansion-v4c.json")

SOURCES = [
    ("aosp-main", os.path.join(REFS, "aosp-main-apns-full-conf.xml"), "AOSP main (device/sample et al., fetched 2026-12-30)"),
    ("lineage-22.1", os.path.join(REFS, "lineage-22.1-apns-conf.xml"), "LineageOS 22.1 apns-conf"),
    ("aosp-15", os.path.join(REFS, "aosp-android15-release-apns-full-conf.xml"), "AOSP Android 15 release"),
    ("device-sample-main", os.path.join(REFS, "aosp-device-sample-main-apns-full-conf.xml"), "AOSP device/sample main (older copy)"),
    ("aosp-10", os.path.join(REFS, "aosp-android10-release-apns-full-conf.xml"), "AOSP Android 10 release"),
]
TARGET_MCC = {
    "440": "日本", "441": "日本", "450": "韩国", "452": "越南",
    "454": "中国香港特别行政区", "455": "中国澳门特别行政区",
    "466": "中国台湾地区", "460": "中国大陆",
    "525": "新加坡", "502": "马来西亚", "520": "泰国",
}
REGION_ORDER = ["460", "454", "455", "466", "440", "441", "450", "452", "525", "502", "520"]
ATTR_ORDER = [
    "carrier", "apn", "proxy", "port", "user", "password", "server", "authtype",
    "mcc", "mnc", "type", "mmsc", "mmsproxy", "mmsport", "protocol", "roaming_protocol",
    "mvno_type", "mvno_match_data", "carrier_enabled", "user_visible", "user_editable",
]
KEY_FIELDS = ["mcc", "mnc", "apn", "type", "user", "password", "proxy", "port",
              "mmsc", "mmsproxy", "mmsport", "authtype", "protocol", "roaming_protocol",
              "mvno_type", "mvno_match_data"]


def norm_type(t):
    toks = []
    for x in (t or "").split(","):
        x = x.strip()
        if not x or x.lower() == "xcap":
            continue
        if x not in toks:
            toks.append(x)
    return ",".join(toks)


def clean(a):
    d = {}
    for k in ATTR_ORDER + ["mcc", "mnc"]:
        v = a.get(k)
        if v is not None:
            d[k] = v
    d["type"] = norm_type(d.get("type", ""))
    return d


def norm_mvno(d):
    t = d.get("mvno_type", "")
    v = d.get("mvno_match_data", "")
    if t == "gid" and v:
        v = v.upper().rstrip("F") or v
    return t, v


def key(d):
    vals = []
    for f in KEY_FIELDS:
        if f == "mvno_type":
            vals.append(norm_mvno(d)[0])
        elif f == "mvno_match_data":
            vals.append(norm_mvno(d)[1])
        else:
            vals.append(d.get(f, ""))
    return tuple(vals)


def fmt_entry(d):
    lines = ["  <apn"]
    for k in ATTR_ORDER:
        if k in d and d[k] != "":
            lines.append(f"      {k}={quoteattr(str(d[k]))}")
    lines.append("  />")
    return "\n".join(lines) + "\n"


def main():
    base_bytes = open(BASE, "rb").read()
    base_root = ET.fromstring(base_bytes)
    current = [clean(a) for a in base_root.findall("apn")]
    seen = {key(d) for d in current}
    entries = list(current)
    src_counts = collections.Counter()
    skipped_empty = collections.Counter()
    added = []

    for src, path, _desc in SOURCES:
        rows = ET.parse(path).getroot().findall("apn")
        for a in rows:
            d = clean(a)
            if d.get("mcc") not in TARGET_MCC:
                continue
            if not d.get("type"):
                skipped_empty[src] += 1
                continue
            k = key(d)
            if k in seen:
                continue
            seen.add(k)
            d["_src"] = src
            entries.append(d)
            added.append(d)
            src_counts[src] += 1
    ref_added = len(added)

    def find_src(mcc, mnc, regex, require_no_mvno=True):
        pat = re.compile(regex)
        out = []
        for d in entries:
            if d.get("mcc") != mcc or d.get("mnc") != mnc:
                continue
            if require_no_mvno and (d.get("mvno_type") or ""):
                continue
            if not pat.search(d.get("carrier", "")):
                continue
            # prefer generic (no mvno) entries; skip legacy base entries lacking mcc/mnc? all have
            out.append(d)
        return out

    alias_log = []

    def add_alias(dst_mcc, dst_mnc, src_mcc, src_mnc, regex, note):
        n = 0
        for d in find_src(src_mcc, src_mnc, regex):
            nd = dict(d)
            nd["mcc"] = dst_mcc
            nd["mnc"] = dst_mnc
            nd["_src"] = "alias:" + note
            k = key(nd)
            if k in seen:
                continue
            seen.add(k)
            entries.append(nd)
            n += 1
        alias_log.append({"dst": f"{dst_mcc}-{dst_mnc}", "src": f"{src_mcc}-{src_mnc}", "note": note, "added": n})

    # --- operator alias MNCs (same operator, additional assigned MNCs) ---
    add_alias("440", "00", "440", "20", r"^Y!mobile$|^Application$", "Y!mobile (SoftBank) 440-00")
    add_alias("440", "21", "440", "20", r"^(Soft[Bb]ank ?\(|SBM$|IMS$)", "SoftBank 440-21")
    add_alias("441", "01", "440", "20", r"^(Soft[Bb]ank ?\(|SBM$|IMS$)", "SoftBank 441-01")
    add_alias("440", "01", "440", "51", r"^(au\(|LTE NET|Tethering_LTE NET|IMS$|Emergency$)", "KDDI/au 440-01")
    add_alias("440", "53", "440", "51", r"^(au\(|LTE NET|Tethering_LTE NET|IMS$|Emergency$)", "au 440-53")
    add_alias("450", "02", "450", "08", r"^KT", "KT 450-02")
    add_alias("450", "04", "450", "08", r"^KT", "KT 450-04")
    add_alias("450", "07", "450", "08", r"^KT", "KT 450-07")
    add_alias("450", "11", "450", "05", r"^SKT", "SKT/Tplus 450-11")
    add_alias("450", "12", "450", "05", r"^SKT", "SKT 450-12")
    add_alias("454", "20", "454", "00", r"^(csl$|csl Tethering$|1O1O$|1O1O Tethering$|IMS$)", "CSL/PCCW 454-20")
    add_alias("454", "29", "454", "00", r"^(csl$|csl Tethering$|1O1O$|1O1O Tethering$|IMS$)", "CSL/PCCW 454-29")
    add_alias("455", "06", "455", "00", r"^SmarTone", "SmarTone Macau 455-06")
    add_alias("466", "90", "466", "89", r"^(T Star|台灣大哥大TS|VIBO)", "T Star 466-90")
    add_alias("525", "06", "525", "05", r"^(SH |giga$|StarHub)", "StarHub 525-06")
    add_alias("525", "08", "525", "05", r"^(SH |giga$|StarHub)", "StarHub 525-08")
    add_alias("525", "07", "525", "01", r"^Singtel", "SingTel 525-07")
    add_alias("525", "11", "525", "03", r"^(M1 |Sunsurf)", "M1 525-11")
    add_alias("502", "150", "502", "13", r"^(Celcom|Xpax)", "Tune Talk host Celcom 502-150")
    add_alias("502", "156", "502", "13", r"^(Celcom|Xpax)", "Altel host Celcom 502-156")
    add_alias("520", "02", "520", "15", r"^(TOT|NT )", "NT Mobile 520-02")
    add_alias("520", "17", "520", "15", r"^(TOT|NT )", "NT Mobile 520-17")

    # --- curated documented carrier entries ---
    curated = []

    def add_curated(d, source):
        d = dict(d)
        d["_src"] = "curated:" + source
        k = key(d)
        if k in seen:
            return
        seen.add(k)
        entries.append(d)
        curated.append({"mcc": d["mcc"], "mnc": d["mnc"], "carrier": d["carrier"],
                        "apn": d["apn"], "type": d["type"], "source": source})

    ymobile_v6 = {
        "carrier": "Y!mobile (plus.acs.jp.v6)", "apn": "plus.acs.jp.v6", "user": "ym",
        "password": "ym", "authtype": "2", "mcc": "440", "mnc": "20",
        "type": "default,ia,mms,supl,hipri", "mmsc": "http://mms-s",
        "mmsproxy": "andmms.plusacs.ne.jp", "mmsport": "8080",
        "protocol": "IPV4V6", "roaming_protocol": "IPV4V6",
    }
    add_curated(ymobile_v6, "Y!mobile official APN page (plus.acs.jp.v6, user ym)")
    y2 = dict(ymobile_v6); y2["mcc"] = "440"; y2["mnc"] = "00"; y2["carrier"] = "Y!mobile (plus.acs.jp.v6, 440-00)"
    add_curated(y2, "Y!mobile official APN page + 440-00 alias")

    soracom = {
        "carrier": "Soracom (soracom.io)", "apn": "soracom.io", "user": "sora",
        "password": "sora", "authtype": "3", "mcc": "441", "mnc": "200",
        "type": "default,supl", "protocol": "IPV4V6", "roaming_protocol": "IPV4V6",
    }
    add_curated(soracom, "Soracom APN settings (soracom.io / sora / sora)")
    s2 = dict(soracom); s2["mcc"] = "440"; s2["mnc"] = "10"; s2["carrier"] = "Soracom (soracom.io, 440-10)"
    add_curated(s2, "Soracom APN settings (soracom.io) + docomo MNC alias")

    circles = {
        "carrier": "Circles.Life (sunsurf)", "apn": "sunsurf", "mcc": "525", "mnc": "03",
        "type": "default,ia,supl", "protocol": "IPV4", "roaming_protocol": "IPV4",
    }
    add_curated(circles, "Circles.Life official help article (APN sunsurf, MCC 525 MNC 03)")
    c2 = dict(circles); c2["mnc"] = "09"; c2["carrier"] = "Circles.Life (sunsurf, 525-09)"
    add_curated(c2, "Circles.Life official help article + MVNO MNC 525-09 alias")

    tunetalk = {
        "carrier": "Tune Talk (tunetalk)", "apn": "tunetalk", "authtype": "1",
        "mcc": "502", "mnc": "150", "type": "default,supl",
    }
    add_curated(tunetalk, "Tune Talk official network settings (APN tunetalk, PAP)")
    for mnc, cname in (("13", "Tune Talk (tunetalk, host Celcom 502-13)"), ("19", "Tune Talk (tunetalk, host Celcom 502-19)"), ("10", "Tune Talk (tunetalk, 502-10)")):
        t = dict(tunetalk); t["mnc"] = mnc; t["carrier"] = cname
        add_curated(t, "Tune Talk official network settings + host MNC alias")
    hkbn = {
        "carrier": "HKBN (internet)", "apn": "internet", "mcc": "454", "mnc": "32",
        "type": "default,supl",
    }
    add_curated(hkbn, "HKBN official roaming data SIM APN guide (APN internet; local MNC 454-32)")

    # sort appended entries by MCC region order then mnc/source order; preserve base112 prefix.
    reg_index = {m: i for i, m in enumerate(REGION_ORDER)}

    def sort_key(d):
        return (reg_index.get(d.get("mcc", ""), 99), d.get("mnc", ""), d.get("carrier", ""), d.get("apn", ""), d.get("type", ""))

    appended = [d for d in entries if d not in current and d.get("_src")]
    appended.sort(key=sort_key)
    body = base_bytes.rstrip()
    assert body.endswith(b"</apns>")
    body = body[:-len(b"</apns>")].rstrip()
    new_entries = "".join(fmt_entry(d) for d in appended).encode("utf-8")
    out_bytes = body + b"\n" + new_entries + b"</apns>\n"
    open(OUT, "wb").write(out_bytes)

    # ---------- summary / coverage ----------
    merged = current + appended
    by = collections.defaultdict(list)
    for d in merged:
        by[(d.get("mcc", ""), d.get("mnc", ""))].append(d)
    mcc_counts = collections.Counter(d.get("mcc", "") for d in merged)
    add_counts = collections.Counter(d.get("mcc", "") for d in appended)
    region_rows = []
    for mcc in REGION_ORDER:
        rows = by_mcc = [d for d in merged if d.get("mcc") == mcc]
        mncs = sorted({d.get("mnc", "") for d in rows})
        region_rows.append({
            "mcc": mcc, "region": TARGET_MCC[mcc], "entries": len(rows),
            "mncs": mncs, "added": add_counts.get(mcc, 0),
            "carriers": sorted({d.get("carrier", "") for d in rows if d.get("carrier")}),
        })
    # active MNC coverage vs public MCC-MNC list
    mccmnc_path = os.path.join(REFS, "mcc-mnc-list.json")
    gaps = []
    if os.path.isfile(mccmnc_path):
        dataset = json.load(open(mccmnc_path, encoding="utf-8"))
        for mcc in REGION_ORDER:
            present = {d.get("mnc", "") for d in merged if d.get("mcc") == mcc}
            active = []
            for r in dataset:
                if str(r.get("mcc")) != mcc:
                    continue
                if r.get("status") != "Operational":
                    continue
                active.append((str(r.get("mnc")), r.get("brand") or r.get("operator") or ""))
            missing = [(m, n) for m, n in active if m not in present]
            if missing:
                gaps.append({"mcc": mcc, "region": TARGET_MCC[mcc], "missing_operational_mncs": missing})

    report = {
        "generated": "2026-12-30",
        "base": {"file": "work/analysis/apn-v4/apns-conf.v4-base112.xml", "sha256": hashlib.sha256(base_bytes).hexdigest(),
                 "entries": len(current)},
        "output": {"file": "out/modules-v4/apns-conf.xml", "sha256": hashlib.sha256(out_bytes).hexdigest(),
                   "bytes": len(out_bytes), "entries": len(merged)},
        "sources": [{"id": s, "file": os.path.relpath(p, WORK), "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(), "desc": d}
                    for s, p, d in SOURCES],
        "added_from_refs": ref_added,
        "added_aliases_total": sum(a["added"] for a in alias_log),
        "added_curated_total": len(curated),
        "added_total": len(appended),
        "src_counts": dict(src_counts),
        "skipped_empty_or_xcap_only": dict(skipped_empty),
        "aliases": alias_log,
        "curated": curated,
        "regions": region_rows,
        "gaps": gaps,
        "note": "Type tokens containing xcap are removed (unsupported by this Android 10 framework); empty-type/xcap-only entries are skipped. Niche MVNOs without public APN data remain uncovered and are listed in gaps.",
    }
    json.dump(report, open(REPORT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("base", len(current), "added", len(appended), "total", len(merged), "bytes", len(out_bytes))
    for r in region_rows:
        print(f"  {r['mcc']} {r['region']}: {r['entries']} entries ({r['added']} added), mncs={len(r['mncs'])}")
    print("aliases:", [(a["dst"], a["added"]) for a in alias_log])
    print("curated:", len(curated))
    for g in gaps:
        print("GAP", g["mcc"], g["region"], g["missing_operational_mncs"])


if __name__ == "__main__":
    main()
