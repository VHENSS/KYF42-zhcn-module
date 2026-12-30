# KYF42 Chinese V1 — Four-tier Magisk Modules

Unofficial Magisk modules for KYF42 (Kyocera Android 10 keypad phone, build `1.141PR.0140.a`, Magisk 31.1). The `main` branch contains **module-related files only**: four safety-audited main module zips, `apns-conf.xml`, docs, audit/validation tools, helper source, and simple adb batch scripts. The four main modules contain **no third-party APKs**. A separately labelled optional release, [`v1-enhanced`](https://github.com/VHENSS/KYF42-zhcn-module/releases/tag/v1-enhanced), bundles L4 with the third-party 35Garaho launcher and is **not** part of the safety-audited main modules. This repository contains **no system images, root images, firmware, or EDL backups**.

## Tiers

| Tier | File | Notes |
|---|---|---|
| L1 | `KYF42-zhcn-V1-zh-only-module.zip` | 105 translation RROs + 6-language picker |
| L2 | `KYF42-zhcn-V1-zh-trim-module.zip` | L1 + reversible au trimming (core 10 packages) |
| L3 | `KYF42-zhcn-V1-zh-trim-apn-module.zip` | L2 + enhanced APN library (821 definitions) |
| L4 | `KYF42-zhcn-V1-full-module.zip` | L3 + wallpaper RRO + boot/shutdown animations; stock AfpHome retained |

See `README.md` (Chinese) for details, hashes, installation, security and limitations.

## Optional enhanced release (L4 + 35Garaho, third-party)

- Release [`v1-enhanced`](https://github.com/VHENSS/KYF42-zhcn-module/releases/tag/v1-enhanced): `KYF42-zhcn-V1-full-35garaho-module.zip`, 19,411,826 bytes, SHA-256 `4c88d432a8e8371b8f179266147bb30dce337a0c1915a8c9d816b53501a00ff0`.
- Identical to L4 except `module.prop`, `README.md`, and the byte-identical `system/product/app/35Garaho/35Garaho.apk` (original signature unchanged). Same module ID `kyf42_zhcn_v4`, `version=V1-35Garaho`, `versionCode=6`.
- 35Garaho is a third-party launcher requesting INTERNET, approximate location, calendar, overlay, `WRITE_SETTINGS`, `REQUEST_DELETE_PACKAGES`, Bluetooth/Wi-Fi and other permissions; it is not covered by the main modules' safety audit. It is **not set as default home**, not pre-granted and not auto-started; stock AfpHome is kept.
- Offline validation: 114/114 PASS (`docs/validation-enhanced.md`). Not yet fully tested on a real device.

## `＋メッセージ(SMS)` app name is not translated

`＋メッセージ(SMS)` is Kyocera's built-in **SMS/MMS app** (`com.kddi.android.cmail`, `PlusMessage.apk`). Its launcher label comes from a hard-coded literal `<application android:label="＋メッセージ(SMS)">` in the APK manifest, not from a `@string/...` resource. RRO overlays can replace resources (the existing overlay already provides `string/app_name` in Chinese), but cannot change a literal manifest attribute. Changing it would require modifying and re-signing the system APK, which would change its signature and may break signature permissions, app data/KeyStore and update compatibility. The modules deliberately **do not modify or re-sign any system APK**, so the entry keeps its Japanese label while translatable UI strings remain translated.

## Key points

- **Native APN**: the module only writes the merged APN source `/product/etc/apns-conf.xml`; Android's TelephonyProvider selects APNs natively by SIM MCC/MNC. No SIM monitoring, no logcat listener, no background service. `post-fs-data.sh` rebuilds `telephony.db` only when the APN file hash changes (never `mmssms.db`).
- **Coverage**: 821 APN definitions across 11 MCCs — Mainland China, Hong Kong SAR, Macau SAR, Taiwan region, Japan, South Korea, Vietnam, Singapore, Malaysia, Thailand. 801 rows in the on-device database due to Android's SQLite uniqueness dedupe.
- **Safety**: main modules contain no third-party APKs; 110 resource-only RROs and 2 self-built helpers; no INTERNET/SMS/contacts/location/storage permissions; scripts are offline, non-destructive, reversible. Static security audit: 147/147 PASS. Offline validation: 223/223 PASS.
- **Removed from main modules**: 35Garaho third-party launcher (it requests INTERNET/location/calendar etc.) is not included in L1–L4; stock AfpHome is kept. It is only available in the clearly labelled optional enhanced release.
- **Not included in `main`**: system/root/firmware/EDL images, old v3 artifacts, or a standalone `35Garaho.apk` (the enhanced release asset bundles it with L4).
- **System updates**: existing RRO resources with unchanged names usually keep working; new/renamed resources may stay untranslated; APN path/DB changes or component removals may require updating the module. The module never modifies system APKs/boot/vbmeta.
- **License**: original code/tools MIT; vendor-derived assets remain property of their rights holders. See `NOTICE.md`.
- **Testing scope**: real-device verification was done on a single KYF42 (build `1.141PR.0140.a`, unlocked, stock firmware + Magisk 31.1 root); it is not an untouched locked device, and no second KYF42 or PonyDroidOS device was used for module testing. Full device testing targeted the final L4; L1–L3 were mainly covered by offline validation and shared-component checks. On-device SIM tests covered only China Telecom 46011 and China Unicom 46001.
