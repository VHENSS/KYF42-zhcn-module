# KYF42 Chinese V1 — Four-tier Magisk Modules

Unofficial Magisk modules for KYF42 (Kyocera Android 10 keypad phone, build `1.141PR.0140.a`, Magisk 31.1). This repository contains **module-related files only**: four module zips, `apns-conf.xml`, docs, audit/validation tools, helper source, and simple adb batch scripts. It contains **no system images, root images, firmware, EDL backups, or third-party launchers**.

## Tiers

| Tier | File | Notes |
|---|---|---|
| L1 | `KYF42-zhcn-V1-zh-only-module.zip` | 105 translation RROs + 6-language picker |
| L2 | `KYF42-zhcn-V1-zh-trim-module.zip` | L1 + reversible au trimming (core 10 packages) |
| L3 | `KYF42-zhcn-V1-zh-trim-apn-module.zip` | L2 + enhanced APN library (821 definitions) |
| L4 | `KYF42-zhcn-V1-full-module.zip` | L3 + wallpaper RRO + boot/shutdown animations; stock AfpHome retained |

See `README.md` (Chinese) for details, hashes, installation, security and limitations.

## Key points

- **Native APN**: the module only writes the merged APN source `/product/etc/apns-conf.xml`; Android's TelephonyProvider selects APNs natively by SIM MCC/MNC. No SIM monitoring, no logcat listener, no background service. `post-fs-data.sh` rebuilds `telephony.db` only when the APN file hash changes (never `mmssms.db`).
- **Coverage**: 821 APN definitions across 11 MCCs — Mainland China, Hong Kong SAR, Macau SAR, Taiwan region, Japan, South Korea, Vietnam, Singapore, Malaysia, Thailand. 801 rows in the on-device database due to Android's SQLite uniqueness dedupe.
- **Safety**: main modules contain no third-party APKs; 110 resource-only RROs and 2 self-built helpers; no INTERNET/SMS/contacts/location/storage permissions; scripts are offline, non-destructive, reversible. Static security audit: 147/147 PASS. Offline validation: 223/223 PASS.
- **Removed from main modules**: 35Garaho third-party launcher (it requests INTERNET/location/calendar etc.) is not included; stock AfpHome is kept.
- **Not included**: system/root/firmware/EDL images, 35Garaho, old v3 artifacts.
- **System updates**: existing RRO resources with unchanged names usually keep working; new/renamed resources may stay untranslated; APN path/DB changes or component removals may require updating the module. The module never modifies system APKs/boot/vbmeta.
- **License**: original code/tools MIT; vendor-derived assets remain property of their rights holders. See `NOTICE.md`.
- **Testing scope**: real-device verification was done on a single KYF42 (build `1.141PR.0140.a`, unlocked, stock firmware + Magisk 31.1 root); it is not an untouched locked device, and no second KYF42 or PonyDroidOS device was used for module testing. Full device testing targeted the final L4; L1–L3 were mainly covered by offline validation and shared-component checks. On-device SIM tests covered only China Telecom 46011 and China Unicom 46001.
