# KYF42 中文 V1 四层 Magisk 模块 · 离线校验报告

- 生成时间：2026-12-30 14:20:49 JST（Asia/Tokyo）
- 范围：仅离线校验；设备侧记录见 `report/apn-v4-device-test.md`。
- 结果：**223/223 PASS，0 FAIL**

## 1. 交付物指纹

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `KYF42-zhcn-V1-zh-only-module.zip` | 3,314,715 | `0293ca38edf63e7b57480df9830b8abbb7b4c087a1d665e2842e7961f921324e` |
| `KYF42-zhcn-V1-zh-trim-module.zip` | 3,343,950 | `059672d549de1ee2cd45eef030dfeb4cc60ad96992d00fbe9abadb06a4f269e9` |
| `KYF42-zhcn-V1-zh-trim-apn-module.zip` | 3,362,405 | `fdfcd33a5e0bc163e5cfc97bfb5b4e3d5a833140a9930aa7ed88ed833119a268` |
| `KYF42-zhcn-V1-full-module.zip` | 13,935,087 | `f04025d13462398c4471dbf8b97516d1f92713aed55530bde7e3033ab813b2f3` |
| `apns-conf.xml` | 170,837 | `710b7e54982ac61025775159d95e3f479e0fbabcf0827099c2a32ca1ac005cb4` |

## 2. 四层结构

| 层 | 版本名 | 翻译 RRO | 精简 | 强化 APN 库（原生选择） | 壁纸/开机动画（原厂桌面） | 文件数（zip） | module.prop id |
|---|---|---|---|---|---|---:|---|
| L1 | 仅汉化 | 105 | 无 | 无 | 无 | 114 | `kyf42_zhcn_v4` |
| L2 | 汉化+精简 | 105 | 有 | 无 | 无 | 119 | `kyf42_zhcn_v4` |
| L3 | 汉化+精简+APN | 105 | 有 | 有 | 无 | 121 | `kyf42_zhcn_v4` |
| L4 | 汉化+精简+APN+壁纸+开机动画（原厂桌面） | 105 | 有 | 有 | 有 | 124 | `kyf42_zhcn_v4` |

- 四层共用同一模块 ID `kyf42_zhcn_v4`、版本 `V1`（versionCode 5）；**只能安装一个**，安装另一层会替换当前层。
- 逐层增量：L1→L2 增加精简 3 个特殊 RRO + 安全文件夹 helper + `debloat.list`；L2→L3 增加 `apns-conf.xml` + `post-fs-data.sh`；L3→L4 增加 2 个动画与壁纸 RRO。其余同名文件逐字节相同。
- 主模块不包含第三方桌面（35Garaho）；L4 保留原厂 AfpHome 桌面。35Garaho 仅作为单独可选附加包保存在 `out/extras/`，含第三方权限/联网行为，不属于本报告的“安全主模块”，也不进 GitHub 主仓库。
- 所有层都带 `service.sh` / `uninstall.sh`：精简层负责停用并记录核心 au 包；不含精简层的 L1 会在启动时恢复此前被精简层停用的包。
- 精简层不删除 APK；停用方式为 `pm disable-user --user 0`，并记录在 `/data/adb/kyf42_debloat_disabled.txt`。

## 3. 繁体/简体 RRO 四地区校验

- 105 个翻译 RRO 的 `locales` 均包含 `values-zh-rCN / zh-rTW / zh-rHK / zh-rMO`；四个版本均包含全部 105 个。
- `aapt2 dump resources` 四地区逐包数量相等：105/105 通过；四地区合计各 **46,051** 个 locale 资源条目。
- 资源数量一致不等于译文完美；繁体译文见 `report/zh-v4-traditional.md`。

## 4. 强化 APN 库（L3/L4）

- 共 **821 条** = 基础 112 条（27 条原厂 au + 63 条中国大陆 + 22 条早期日港澳追加，前缀逐字节保留）+ 709 条扩充（AOSP main / LineageOS 22.1 / AOSP 10/15 / device-sample 572 条 + 同运营商别名 MNC 126 条 + 官方资料 11 条）。au 前缀 6370 字节与原厂 product `apns-conf.xml` 一致。
- 覆盖（按 MCC）：中国大陆 141、中国香港特别行政区 179、中国澳门特别行政区 44、中国台湾地区 60、日本 140（440/441）、韩国 47、越南 36、新加坡 43、马来西亚 67、泰国 57 条；每个已配置 MCC-MNC 至少有一条 default APN。
- 中国大陆 460 MNC 覆盖：00, 01, 02, 03, 04, 05, 06, 07, 08, 09, 11, 12, 13, 15, 20, 60, 99；中国广电 46015 共 5 条（含 cbnet default）。
- 区域表述：中国大陆、中国香港特别行政区、中国澳门特别行政区、中国台湾地区，以及日本、韩国、越南、新加坡、马来西亚、泰国；不把香港、澳门、台湾地区与其他国家并列。
- 未找到公开 APN 数据的小众 MVNO（如中国香港 454-11/22/24、中国台湾地区 466-09/10/12、日本 440-05/09、441-00/205、韩国 450-01、新加坡 525-12、马来西亚 502-157、泰国 520-09）未强行编造，详见 `report/apn-v4-expansion.md`。
- L1/L2 不含 APN 文件与 `post-fs-data.sh`；L3/L4 的 APN 与 `out/modules-v4/apns-conf.xml` 哈希一致。
- `post-fs-data.sh` 仅在 APN 文件哈希变化时清一次旧 `telephony.db*` / APN 偏好，不碰 `mmssms.db`；APN 选择完全由 Android TelephonyProvider 按 SIM 的 MCC/MNC 原生匹配，不依赖任何自定义选网逻辑。
- `service.sh` 只负责精简层 au 包的停用/恢复，不含 APN 选择/界面修正逻辑，不监听 SIM、不读 logcat；处理完即退出，不常驻后台。

## 5. 精简层与隐私（合规）

- 精简层核心停用清单 10 项，与 `KYF42-zhcn-v3-adb-setup.sh` 的 `CORE_PACKAGES` 完全一致；可选包（au Market/SmartPass 等）不在默认清单。
- 恢复路径：卸载模块 (`uninstall.sh`)、安装 L1、或创建 `/data/adb/kyf42_debloat_off` 后重启。
- 模块不监听 SIM、不读 logcat、不读 IMSI/ICCID/手机号/短信/通话/联系人；APN 数据选择由 Android 原生 TelephonyProvider 完成。`service.sh` 只读取包启用状态/记录文件用于精简停用与恢复；无网络命令/无 URL，日志只写 `/data/adb/kyf42_v1.log`。
- 模块不向任何服务器发送数据，不含后门、不格机、不清用户数据；卸载时恢复精简停用的包，APN 源库随模块卸载消失。

## 6. 语言选择器 / 壁纸 / 动画

- 选择器 `Kyf42LocalePicker.apk`：25208 B，SHA-256 `e567045ea59690c5164b274be8ef8c8d2524a1ee82b7e596cb39d44f1de39d17`；6 个标签与 6 个 locale tag、`updateLocales` 均在 APK 内；四层均包含。
- NFP Language 行 RRO 指向 `org.kyf42.locale.LocalePickerActivity`，四层均包含。
- 壁纸 RRO、开机/关机动画仅在 L4；原厂 AfpHome 桌面保留；四个主模块均不含 35Garaho 或其它第三方桌面/联网应用。
- 35Garaho（ZESLauncher，第三方开源）申请 INTERNET、定位、日历等权限；已移出主模块，只保留为 `out/extras/` 的单独可选附加包，不进 GitHub 主仓库。

## 7. 检查项明细

| 检查项 | 结果 | 说明 |
|---|---|---|
| `artifact.zh_only.exists` | PASS |  |
| `artifact.zh_only.size_matches_build_json` | PASS | 3314715 vs 3314715 |
| `artifact.zh_only.sha_matches_build_json` | PASS | 0293ca38edf63e7b57480df9830b8abbb7b4c087a1d665e2842e7961f921324e |
| `artifact.zh_only.build_json_all_checks` | PASS |  |
| `artifact.zh_only.build_json_flags` | PASS |  |
| `artifact.zh_trim.exists` | PASS |  |
| `artifact.zh_trim.size_matches_build_json` | PASS | 3343950 vs 3343950 |
| `artifact.zh_trim.sha_matches_build_json` | PASS | 059672d549de1ee2cd45eef030dfeb4cc60ad96992d00fbe9abadb06a4f269e9 |
| `artifact.zh_trim.build_json_all_checks` | PASS |  |
| `artifact.zh_trim.build_json_flags` | PASS |  |
| `artifact.zh_trim_apn.exists` | PASS |  |
| `artifact.zh_trim_apn.size_matches_build_json` | PASS | 3362405 vs 3362405 |
| `artifact.zh_trim_apn.sha_matches_build_json` | PASS | fdfcd33a5e0bc163e5cfc97bfb5b4e3d5a833140a9930aa7ed88ed833119a268 |
| `artifact.zh_trim_apn.build_json_all_checks` | PASS |  |
| `artifact.zh_trim_apn.build_json_flags` | PASS |  |
| `artifact.full.exists` | PASS |  |
| `artifact.full.size_matches_build_json` | PASS | 13935087 vs 13935087 |
| `artifact.full.sha_matches_build_json` | PASS | f04025d13462398c4471dbf8b97516d1f92713aed55530bde7e3033ab813b2f3 |
| `artifact.full.build_json_all_checks` | PASS |  |
| `artifact.full.build_json_flags` | PASS |  |
| `zip.zh_only.testzip` | PASS | None |
| `zip.zh_only.no_duplicate_entries` | PASS | [] |
| `zip.zh_only.no_path_traversal` | PASS |  |
| `zip.zh_only.no_dotfiles` | PASS |  |
| `zip.zh_only.no_replace` | PASS |  |
| `zip.zh_only.has_module_prop` | PASS |  |
| `zip.zh_only.has_readme` | PASS |  |
| `zip.zh_trim.testzip` | PASS | None |
| `zip.zh_trim.no_duplicate_entries` | PASS | [] |
| `zip.zh_trim.no_path_traversal` | PASS |  |
| `zip.zh_trim.no_dotfiles` | PASS |  |
| `zip.zh_trim.no_replace` | PASS |  |
| `zip.zh_trim.has_module_prop` | PASS |  |
| `zip.zh_trim.has_readme` | PASS |  |
| `zip.zh_trim_apn.testzip` | PASS | None |
| `zip.zh_trim_apn.no_duplicate_entries` | PASS | [] |
| `zip.zh_trim_apn.no_path_traversal` | PASS |  |
| `zip.zh_trim_apn.no_dotfiles` | PASS |  |
| `zip.zh_trim_apn.no_replace` | PASS |  |
| `zip.zh_trim_apn.has_module_prop` | PASS |  |
| `zip.zh_trim_apn.has_readme` | PASS |  |
| `zip.full.testzip` | PASS | None |
| `zip.full.no_duplicate_entries` | PASS | [] |
| `zip.full.no_path_traversal` | PASS |  |
| `zip.full.no_dotfiles` | PASS |  |
| `zip.full.no_replace` | PASS |  |
| `zip.full.has_module_prop` | PASS |  |
| `zip.full.has_readme` | PASS |  |
| `module_prop.zh_only.id` | PASS | kyf42_zhcn_v4 |
| `module_prop.zh_only.version` | PASS |  |
| `module_prop.zh_only.versionCode` | PASS |  |
| `module_prop.zh_only.author` | PASS |  |
| `module_prop.zh_only.name/description` | PASS |  |
| `module_prop.zh_trim.id` | PASS | kyf42_zhcn_v4 |
| `module_prop.zh_trim.version` | PASS |  |
| `module_prop.zh_trim.versionCode` | PASS |  |
| `module_prop.zh_trim.author` | PASS |  |
| `module_prop.zh_trim.name/description` | PASS |  |
| `module_prop.zh_trim_apn.id` | PASS | kyf42_zhcn_v4 |
| `module_prop.zh_trim_apn.version` | PASS |  |
| `module_prop.zh_trim_apn.versionCode` | PASS |  |
| `module_prop.zh_trim_apn.author` | PASS |  |
| `module_prop.zh_trim_apn.name/description` | PASS |  |
| `module_prop.full.id` | PASS | kyf42_zhcn_v4 |
| `module_prop.full.version` | PASS |  |
| `module_prop.full.versionCode` | PASS |  |
| `module_prop.full.author` | PASS |  |
| `module_prop.full.name/description` | PASS |  |
| `module_prop.same_id_all_tiers` | PASS |  |
| `module_prop.names_distinct` | PASS |  |
| `module_prop.descriptions_distinct` | PASS |  |
| `module_prop.tier_order` | PASS |  |
| `overlays.count_105_ok` | PASS | 105/105 |
| `overlays.all_have_4_locales` | PASS |  |
| `special.count_5_ok` | PASS | ['afphome-entry', 'nfp-langentry', 'nfp-ui', 'p2-animscale', 'wallpapers'] |
| `helper.locale-picker.status_ok` | PASS | ok |
| `helper.locale-picker.sha_matches_index` | PASS |  |
| `helper.safety-folder.status_ok` | PASS | ok |
| `helper.safety-folder.sha_matches_index` | PASS |  |
| `module_script.post-fs-data.sh.exists` | PASS |  |
| `module_script.service.sh.exists` | PASS |  |
| `module_script.uninstall.sh.exists` | PASS |  |
| `module_script.customize.sh.exists` | PASS |  |
| `module_script.debloat.list.exists` | PASS |  |
| `contents.zh_only.extra_files` | PASS | [] |
| `contents.zh_only.missing_files` | PASS | [] |
| `contents.zh_only.all_hashes_match` | PASS | [] |
| `contents.zh_only.translation_rro_count` | PASS |  |
| `contents.zh_only.has_picker` | PASS |  |
| `contents.zh_only.has_allowlists` | PASS |  |
| `contents.zh_only.has_nfp_langentry` | PASS |  |
| `contents.zh_only.has_service_uninstall_customize` | PASS |  |
| `contents.zh_trim.extra_files` | PASS | [] |
| `contents.zh_trim.missing_files` | PASS | [] |
| `contents.zh_trim.all_hashes_match` | PASS | [] |
| `contents.zh_trim.translation_rro_count` | PASS |  |
| `contents.zh_trim.has_picker` | PASS |  |
| `contents.zh_trim.has_allowlists` | PASS |  |
| `contents.zh_trim.has_nfp_langentry` | PASS |  |
| `contents.zh_trim.has_service_uninstall_customize` | PASS |  |
| `contents.zh_trim_apn.extra_files` | PASS | [] |
| `contents.zh_trim_apn.missing_files` | PASS | [] |
| `contents.zh_trim_apn.all_hashes_match` | PASS | [] |
| `contents.zh_trim_apn.translation_rro_count` | PASS |  |
| `contents.zh_trim_apn.has_picker` | PASS |  |
| `contents.zh_trim_apn.has_allowlists` | PASS |  |
| `contents.zh_trim_apn.has_nfp_langentry` | PASS |  |
| `contents.zh_trim_apn.has_service_uninstall_customize` | PASS |  |
| `contents.full.extra_files` | PASS | [] |
| `contents.full.missing_files` | PASS | [] |
| `contents.full.all_hashes_match` | PASS | [] |
| `contents.full.translation_rro_count` | PASS |  |
| `contents.full.has_picker` | PASS |  |
| `contents.full.has_allowlists` | PASS |  |
| `contents.full.has_nfp_langentry` | PASS |  |
| `contents.full.has_service_uninstall_customize` | PASS |  |
| `chain.zh_only_subset_zh_trim` | PASS | [] |
| `chain.zh_only_to_zh_trim_exact_extras` | PASS | ['debloat.list', 'system/product/app/Kyf42SafetyFolder/Kyf42SafetyFolder.apk', 'system/product/overlay/Kyf42Entry_jp.kyocera.afphome/Kyf42Entry_jp.kyocera.af... |
| `chain.zh_only_zh_trim_shared_identical` | PASS | [] |
| `chain.zh_only_zh_trim_prop_readme_differ` | PASS |  |
| `chain.zh_trim_subset_zh_trim_apn` | PASS | [] |
| `chain.zh_trim_to_zh_trim_apn_exact_extras` | PASS | ['post-fs-data.sh', 'system/product/etc/apns-conf.xml'] |
| `chain.zh_trim_zh_trim_apn_shared_identical` | PASS | [] |
| `chain.zh_trim_zh_trim_apn_prop_readme_differ` | PASS |  |
| `chain.zh_trim_apn_subset_full` | PASS | [] |
| `chain.zh_trim_apn_to_full_exact_extras` | PASS | ['system/product/media/bootanimation.zip', 'system/product/media/shutdownanimation.zip', 'system/product/overlay/Kyf42Wallpapers/Kyf42Wallpapers.apk'] |
| `chain.zh_trim_apn_full_shared_identical` | PASS | [] |
| `chain.zh_trim_apn_full_prop_readme_differ` | PASS |  |
| `boundary.zh_only.trim` | PASS |  |
| `boundary.zh_only.apn` | PASS |  |
| `boundary.zh_only.desktop` | PASS |  |
| `boundary.zh_trim.trim` | PASS |  |
| `boundary.zh_trim.apn` | PASS |  |
| `boundary.zh_trim.desktop` | PASS |  |
| `boundary.zh_trim_apn.trim` | PASS |  |
| `boundary.zh_trim_apn.apn` | PASS |  |
| `boundary.zh_trim_apn.desktop` | PASS |  |
| `boundary.full.trim` | PASS |  |
| `boundary.full.apn` | PASS |  |
| `boundary.full.desktop` | PASS |  |
| `module_script.has_marker` | PASS |  |
| `module_script.reads_module_apn` | PASS |  |
| `module_script.generic_module_path` | PASS |  |
| `module_script.removes_apn_db_only` | PASS |  |
| `module_script.no_pm_clear` | PASS |  |
| `module_script.readiness_cbnet_rakuten` | PASS |  |
| `module_customize.sets_exec_all` | PASS |  |
| `module_customize.same_all_tiers` | PASS |  |
| `service.debloat_features` | PASS |  |
| `service.restore_when_no_trim` | PASS |  |
| `service.no_apn_ui_logic` | PASS |  |
| `service.no_background_watcher` | PASS |  |
| `service.pm_stdin_devnull` | PASS |  |
| `service.debloat_retry_and_record_preserve` | PASS |  |
| `service.log_path` | PASS |  |
| `service.privacy_no_network` | PASS |  |
| `service.privacy_no_personal_ids` | PASS |  |
| `service.no_sim_property_read` | PASS |  |
| `service.zh_only_contains_restore_helper` | PASS |  |
| `uninstall.restores_debloat` | PASS |  |
| `uninstall.same_all_tiers` | PASS |  |
| `debloat.list_10` | PASS | ['com.kddi.selfcare.client', 'com.kddi.selfcare.external', 'jp.co.optim.oru', 'com.au.android.safetynavi.client', 'com.trendmicro.tmmssuite.oemkddi.jp', 'com... |
| `debloat.matches_adb_core_list` | PASS |  |
| `rro_locale_parity.105` | PASS | [] |
| `rro_locale_parity.nonzero` | PASS | 46051 |
| `apn.root` | PASS |  |
| `apn.base112_prefix_preserved` | PASS |  |
| `apn.base112_sha_matches_report` | PASS |  |
| `apn.count_821` | PASS | 821 |
| `apn.sha_matches_expansion_report` | PASS |  |
| `apn.bytes_matches_expansion_report` | PASS | 170837 vs 170837 |
| `apn.expansion_counts` | PASS | {'added_from_refs': 572, 'added_aliases_total': 126, 'added_curated_total': 11, 'added_total': 709} |
| `apn.no_xcap_types` | PASS |  |
| `apn.all_entries_have_type` | PASS |  |
| `apn.region_counts` | PASS | {'440': 132, '001': 5, '414': 1, '428': 1, '460': 141, '454': 179, '455': 44, '466': 60, '441': 8, '450': 47, '452': 36, '525': 43, '502': 67, '520': 57} |
| `apn.every_mnc_has_default` | PASS | [] |
| `apn.460_mnc_set` | PASS | ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '11', '12', '13', '15', '20', '60', '99'] |
| `apn.cbn_46015_at_least_4` | PASS | 5 |
| `apn.cbn_has_cbnet_default` | PASS |  |
| `apn.mcc460_has_default` | PASS |  |
| `apn.requested_carriers_present` | PASS | [] |
| `apn.alias_mncs_present` | PASS | [] |
| `apn.alias_mncs_have_default` | PASS | [] |
| `apn.circles_sunsurf` | PASS |  |
| `apn.tunetalk_present` | PASS |  |
| `apn.au_prefix_identical` | PASS | prefix=6370 |
| `apn.in_apn_tiers_matches_source` | PASS |  |
| `apn.not_in_zh_only_or_trim` | PASS |  |
| `picker.integration_all_checks` | PASS |  |
| `picker.sha` | PASS |  |
| `picker.size` | PASS | 25208 |
| `picker.6_labels_in_apk` | PASS |  |
| `picker.6_tags_in_apk` | PASS |  |
| `picker.uses_updateLocales` | PASS |  |
| `rro.nfp_langentry_points_to_picker` | PASS |  |
| `trim.afphome-entry.hash_in_trim_tiers` | PASS |  |
| `trim.afphome-entry.absent_in_zh_only` | PASS |  |
| `trim.afphome-entry.target_ok` | PASS |  |
| `trim.nfp-ui.hash_in_trim_tiers` | PASS |  |
| `trim.nfp-ui.absent_in_zh_only` | PASS |  |
| `trim.nfp-ui.target_ok` | PASS |  |
| `trim.p2-animscale.hash_in_trim_tiers` | PASS |  |
| `trim.p2-animscale.absent_in_zh_only` | PASS |  |
| `trim.p2-animscale.target_ok` | PASS |  |
| `trim.safety_folder_helper_in_trim_tiers` | PASS |  |
| `trim.safety_folder_absent_in_zh_only` | PASS |  |
| `trim.safety_folder_inner_classes_present` | PASS |  |
| `no_thirdparty_launcher.zh_only` | PASS |  |
| `no_thirdparty_launcher.zh_trim` | PASS |  |
| `no_thirdparty_launcher.zh_trim_apn` | PASS |  |
| `no_thirdparty_launcher.full` | PASS |  |
| `full.animations_present` | PASS |  |
| `full.wallpapers_present` | PASS |  |
| `optional_garaho_addon.separate_from_main` | PASS | optional add-on is kept outside out/modules-v4 and outside the GitHub main repo |
| `sums.zh_only` | PASS | 0293ca38edf63e7b57480df9830b8abbb7b4c087a1d665e2842e7961f921324e |
| `sums.zh_trim` | PASS | 059672d549de1ee2cd45eef030dfeb4cc60ad96992d00fbe9abadb06a4f269e9 |
| `sums.zh_trim_apn` | PASS | fdfcd33a5e0bc163e5cfc97bfb5b4e3d5a833140a9930aa7ed88ed833119a268 |
| `sums.full` | PASS | f04025d13462398c4471dbf8b97516d1f92713aed55530bde7e3033ab813b2f3 |
| `sums.apn` | PASS |  |
| `adb_scripts.plain_files_present` | PASS |  |
| `adb_scripts.optional_list_in_bat` | PASS |  |
| `sums.readme` | PASS |  |
| `sums.no_old_v4_modules` | PASS |  |

## 8. 未做/未验证（如实声明）

- 精简层自动停用/恢复、切换层恢复、完整层桌面/壁纸/动画的实机表现已在 `report/apn-v4-device-test.md` 记录；其中强化 APN 库的 821 条并非每条都经过实卡验证。
- Windows `.bat` 只做过静态检查；未在真实 Windows 运行；adb 批处理/Shell 脚本只是普通 `adb shell pm ...` 命令。
- 繁体译文、各运营商 APN/VoLTE/MMS、iWnnIME 无拼音输入等限制见各自报告。
- 与已刷 v3 镜像叠加、或与其他 Magisk 模块同时安装的影响未验证；旧 ID 模块（`kyf42_zhcn_v4_base`/`_full`）需先卸载。
- 35Garaho 可选附加包不在主模块安全声明范围内；安装前请阅读 `out/extras/README-35Garaho.md` 的权限/联网说明。

