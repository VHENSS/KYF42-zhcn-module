# KYF42 V1 强化 APN 库（v4c）说明与覆盖报告

- 日期：2026-12-30；输出：`out/modules-v4/apns-conf.xml`（821 条定义，170837 B，SHA-256 `710b7e54982ac61025775159d95e3f479e0fbabcf0827099c2a32ca1ac005cb4`）。
- 基础：保留原 112 条（27 条原厂 au + 63 条中国大陆 + 22 条早期日港澳追加）为前缀，逐字节不变；追加 709 条：AOSP/Lineage/device-sample 572 条 + 同运营商别名 MNC 126 条 + 官方资料 11 条。
- 区域表述：**中国大陆、中国香港特别行政区、中国澳门特别行政区、中国台湾地区（两岸三地），以及日本、韩国、越南、新加坡、马来西亚、泰国**。香港、澳门、台湾地区不作为国家与外国并列；MCC 仅为技术编号。

## 1. 覆盖数量（按 MCC / 区域）

| MCC | 区域 | 条目数 | 本次新增 | MNC 数 |
|---|---|---:|---:|---:|
| 460 | 中国大陆 | 141 | 78 | 17 |
| 454 | 中国香港特别行政区 | 179 | 173 | 25 |
| 455 | 中国澳门特别行政区 | 44 | 38 | 8 |
| 466 | 中国台湾地区 | 60 | 60 | 10 |
| 440 | 日本 | 132 | 102 | 12 |
| 441 | 日本 | 8 | 8 | 2 |
| 450 | 韩国 | 47 | 47 | 8 |
| 452 | 越南 | 36 | 36 | 7 |
| 525 | 新加坡 | 43 | 43 | 11 |
| 502 | 马来西亚 | 67 | 67 | 18 |
| 520 | 泰国 | 57 | 57 | 11 |

- 合计 **821 条定义**；所有已配置 MCC-MNC 均至少有 1 条 `default` APN。
- 实机 `telephony.db` 导入 **801 行**：TelephonyProvider 的 SQLite 唯一约束按 `numeric/apn/type/mmsc/proxy/...` 去重，合并了 20 条重复定义；XML 中所有条目的 `numeric+apn+type` 在库中均可找到。

## 2. 来源

| 来源 | 说明 | SHA-256 |
|---|---|---|
| `work/analysis/apn-v4/refs/aosp-main-apns-full-conf.xml` | AOSP main (device/sample et al., fetched 2026-12-30) | `9e44015793ec01d0773123103dca19b181fbc5fdd43cfc1b1d5cfacbda622726` |
| `work/analysis/apn-v4/refs/lineage-22.1-apns-conf.xml` | LineageOS 22.1 apns-conf | `1a3e233a34b35781e16b989ae9754d2849e1cb77111d69b8552f010e88c4a61b` |
| `work/analysis/apn-v4/refs/aosp-android15-release-apns-full-conf.xml` | AOSP Android 15 release | `2bcce09d434f6d166443366026563f4faa4d1631fb9e9609b0ef849eaf085a44` |
| `work/analysis/apn-v4/refs/aosp-device-sample-main-apns-full-conf.xml` | AOSP device/sample main (older copy) | `9e44015793ec01d0773123103dca19b181fbc5fdd43cfc1b1d5cfacbda622726` |
| `work/analysis/apn-v4/refs/aosp-android10-release-apns-full-conf.xml` | AOSP Android 10 release | `5fa41d5ac57f1dac8b9c72d0180b35395839d74c618b4b8289d1d9b44191addf` |

处理规则：
- 仅取上述 MCC 的条目；`xcap` 类型因本机 Android 10 不支持而移除；移除后无类型的条目（含 xcap-only）跳过，共跳过记录：{"aosp-main": 39, "lineage-22.1": 10, "aosp-15": 39, "device-sample-main": 39, "aosp-10": 8}。
- 技术签名去重（mcc/mnc/apn/type/user/password/proxy/port/mms*/authtype/protocol/roaming/mvno*）；gid 的尾部 `F` 归一；保留当前 112 条为前缀。
- 少量同名 APN 但不同 user/password 的定义（如部分日本 MVNO）在导入时仍会被 Android 数据库唯一约束合并为一行；这是 TelephonyProvider 的既有行为。

## 3. 同运营商别名 MNC 补齐

| 目标 | 来源 | 说明 | 新增 |
|---|---|---|---:|
| 440-00 | 440-20 | Y!mobile (SoftBank) 440-00 | 2 |
| 440-21 | 440-20 | SoftBank 440-21 | 7 |
| 441-01 | 440-20 | SoftBank 441-01 | 7 |
| 440-01 | 440-51 | KDDI/au 440-01 | 11 |
| 440-53 | 440-51 | au 440-53 | 11 |
| 450-02 | 450-08 | KT 450-02 | 6 |
| 450-04 | 450-08 | KT 450-04 | 6 |
| 450-07 | 450-08 | KT 450-07 | 6 |
| 450-11 | 450-05 | SKT/Tplus 450-11 | 5 |
| 450-12 | 450-05 | SKT 450-12 | 6 |
| 454-20 | 454-00 | CSL/PCCW 454-20 | 4 |
| 454-29 | 454-00 | CSL/PCCW 454-29 | 4 |
| 455-06 | 455-00 | SmarTone Macau 455-06 | 5 |
| 466-90 | 466-89 | T Star 466-90 | 9 |
| 525-06 | 525-05 | StarHub 525-06 | 6 |
| 525-08 | 525-05 | StarHub 525-08 | 6 |
| 525-07 | 525-01 | SingTel 525-07 | 3 |
| 525-11 | 525-03 | M1 525-11 | 4 |
| 502-150 | 502-13 | Tune Talk host Celcom 502-150 | 4 |
| 502-156 | 502-13 | Altel host Celcom 502-156 | 4 |
| 520-02 | 520-15 | NT Mobile 520-02 | 5 |
| 520-17 | 520-15 | NT Mobile 520-17 | 5 |

## 4. 官方资料补充条目

| MCC-MNC | 名称 | APN | 类型 | 来源 |
|---|---|---|---|---|
| 440-20 | Y!mobile (plus.acs.jp.v6) | `plus.acs.jp.v6` | `default,ia,mms,supl,hipri` | Y!mobile official APN page (plus.acs.jp.v6, user ym) |
| 440-00 | Y!mobile (plus.acs.jp.v6, 440-00) | `plus.acs.jp.v6` | `default,ia,mms,supl,hipri` | Y!mobile official APN page + 440-00 alias |
| 441-200 | Soracom (soracom.io) | `soracom.io` | `default,supl` | Soracom APN settings (soracom.io / sora / sora) |
| 440-10 | Soracom (soracom.io, 440-10) | `soracom.io` | `default,supl` | Soracom APN settings (soracom.io) + docomo MNC alias |
| 525-03 | Circles.Life (sunsurf) | `sunsurf` | `default,ia,supl` | Circles.Life official help article (APN sunsurf, MCC 525 MNC 03) |
| 525-09 | Circles.Life (sunsurf, 525-09) | `sunsurf` | `default,ia,supl` | Circles.Life official help article + MVNO MNC 525-09 alias |
| 502-150 | Tune Talk (tunetalk) | `tunetalk` | `default,supl` | Tune Talk official network settings (APN tunetalk, PAP) |
| 502-13 | Tune Talk (tunetalk, host Celcom 502-13) | `tunetalk` | `default,supl` | Tune Talk official network settings + host MNC alias |
| 502-19 | Tune Talk (tunetalk, host Celcom 502-19) | `tunetalk` | `default,supl` | Tune Talk official network settings + host MNC alias |
| 502-10 | Tune Talk (tunetalk, 502-10) | `tunetalk` | `default,supl` | Tune Talk official network settings + host MNC alias |
| 454-32 | HKBN (internet) | `internet` | `default,supl` | HKBN official roaming data SIM APN guide (APN internet; local MNC 454-32) |

## 5. 尚未覆盖 / 未找到公开 APN 的 MNC

以下按公开 MCC-MNC 列表中状态为 Operational 但未找到可靠公开 APN 的 MNC 未强行编造；如后续拿到官方 APN，可在下一版补充：

- 454（中国香港特别行政区）：11 China-Hong Kong Telecom、22 263 Mobile Communications (HongKong) Limited、24 Multibyte Info Technology Ltd
- 466（中国台湾地区）：09 VMAX、10 G1、12 Ambit Microsystems
- 440（日本）：05 Wireless City Planning Inc.、09 Marubeni Network Solutions Inc.
- 441（日本）：00 Wireless City Planning Inc.、205 Katch Network Inc.
- 450（韩国）：01 Globalstar Asia Pacific
- 525（新加坡）：12 Grid
- 502（马来西亚）：157 Telin
- 520（泰国）：09 Royal Thai Police

说明：其中部分为卫星/WiMAX/行业专网/极小众 MVNO；主流 MNO 与大量 MVNO 已覆盖。

## 6. 注意与限制

- 共享 MCC/MNC 的 MVNO（440-10 ahamo/IIJmio、440-20 SoftBank/LINEMO、440-51 au/povo/IIJmio 等）可能仍需在 APN 列表手动选一次；多数情况下系统按 `default` 自动选。
- APN 只负责数据接入点；频段、VoLTE/IMS、5G 由基带与 CarrierConfig 决定。
- 已实卡验证：中国电信 46011（`APN_NAME_CTNET` 自动选中）、中国联通 46001（`APN_NAME_CUNET` 自动选中）；其余 800+ 条未逐条实卡验证。
- 生成脚本：`work/analysis/apn-v4/augment_apn_v4c.py`；基础 112 条：`work/analysis/apn-v4/apns-conf.v4-base112.xml`。

## 7. 生成与校验

- 重新生成：`python3 work/analysis/apn-v4/augment_apn_v4c.py`
- 模块校验：`python3 scripts/validate_modules_v4.py`（223/223 PASS，含 821 条/11 MCC/别名/关键运营商/库前缀检查）
- 安全审计：`python3 scripts/audit_module_v1.py`（147/147 PASS）
