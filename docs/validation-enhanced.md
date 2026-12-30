# KYF42 完整增强版（内置 35Garaho）离线校验报告

- 生成时间：2026-12-30 15:24:52 JST
- 结果：**114/114 PASS**
- 增强版 zip：`out/modules-enhanced/KYF42-zhcn-V1-full-35garaho-module.zip`
- 增强版大小：19,411,826 B
- 增强版 SHA-256：`59ecbed99aac92cba36689e48ac90d13abb669c2406b6cb232dd69e0adb2ae6c`
- 基础 L4 zip：`out/modules-v4/KYF42-zhcn-V1-full-module.zip`（SHA-256 `f04025d13462398c4471dbf8b97516d1f92713aed55530bde7e3033ab813b2f3`）
- 35Garaho APK：`inputs/35Garaho.apk`（SHA-256 `4b475f4a31409f1861f16264a8eb31cc92d7eaa6021a2e2d0821a8d4d25dbcc8`，原签名 `504e5c8ed2d10426…`）

## 范围

- 只校验 `out/modules-enhanced/KYF42-zhcn-V1-full-35garaho-module.zip` 及其相对 L4 的差异；L1–L4 主模块的完整离线校验仍以 `report/validation-v4.md` 为准。
- 本报告证明增强版是 L4 的逐字节超集（仅改 `module.prop`/`README.md`，仅新增 35Garaho APK），不能证明 35Garaho 在真机上的运行稳定性或安全性；增强版尚未整机实测。
- 35Garaho 的第三方权限/联网行为由 35Garaho 自身决定，不在主模块安全声明范围内。

## 关键结论

- 文件集合 = L4 的 122 个文件 + 35Garaho APK；`module.prop`/`README.md` 改写，共 125 个文件。
- L4 的 120 个其它文件（110 个 RRO、2 个 helper APK、APN、动画、壁纸、脚本、白名单等）逐字节一致，文件权限位保留。
- 35Garaho 与 `inputs/35Garaho.apk` 逐字节一致，未重签、未改代码/资源；证书 `CN=ZESLauncher…` 校验通过；无 native 库。
- 脚本与 L4 完全一致：没有新增脚本、没有自动设默认桌面、没有自动授权、没有自动启动、没有 35Garaho 特殊逻辑。
- 模块 ID 与 L1–L4 同为 `kyf42_zhcn_v4`（互斥，只能装一个）；versionCode 6 > L4 的 5；安装增强版会替换 L4，改装 L4 即移除 35Garaho。
- 主模块 L1–L4 未改动（哈希逐一核对），且仍不含 35Garaho/zes.grh。

## 警告与限制

- **增强版不属于“安全主模块”**。35Garaho（`zes.grh`）申请 INTERNET、粗略定位、读取日历、悬浮窗、WRITE_SETTINGS、REQUEST_DELETE_PACKAGES、蓝牙/Wi-Fi、修改音频/通知策略、设置壁纸、展开状态栏等权限；代码内含天气接口。
- 增强版**不设默认桌面、不预授权、不自动启动**；原厂 AfpHome 保留。用户按 Home 键或到“默认应用→主屏幕应用”自行选择。
- 35Garaho targetSdk 35，在 Android 10 基座上可能遇到权限/引导/兼容差异；本次只做静态离线校验，**未在 2039 或 3814 上安装测试**。
- `＋メッセージ(SMS)` 是短信应用（`com.kddi.android.cmail`），名称在 Manifest 写死为字面量，RRO 不能覆盖；按用户决定不改/不重签系统 APK，名称保持日文。

## 校验明细

| 检查项 | 结果 | 说明 |
|---|---|---|
| `base_l4.exists` | PASS |  |
| `base_l4.sha_expected` | PASS | f04025d13462398c4471dbf8b97516d1f92713aed55530bde7e3033ab813b2f3 |
| `base_l4.size_expected` | PASS | 13935087 |
| `base_l4.sha_matches_v4_build_json` | PASS |  |
| `main.zh_only.exists` | PASS |  |
| `main.zh_only.sha_unchanged` | PASS | 0293ca38edf63e7b57480df9830b8abbb7b4c087a1d665e2842e7961f921324e |
| `main.zh_only.size_unchanged` | PASS | 3314715 |
| `main.zh_only.no_35garaho` | PASS |  |
| `main.zh_trim.exists` | PASS |  |
| `main.zh_trim.sha_unchanged` | PASS | 059672d549de1ee2cd45eef030dfeb4cc60ad96992d00fbe9abadb06a4f269e9 |
| `main.zh_trim.size_unchanged` | PASS | 3343950 |
| `main.zh_trim.no_35garaho` | PASS |  |
| `main.zh_trim_apn.exists` | PASS |  |
| `main.zh_trim_apn.sha_unchanged` | PASS | fdfcd33a5e0bc163e5cfc97bfb5b4e3d5a833140a9930aa7ed88ed833119a268 |
| `main.zh_trim_apn.size_unchanged` | PASS | 3362405 |
| `main.zh_trim_apn.no_35garaho` | PASS |  |
| `main.full.exists` | PASS |  |
| `main.full.sha_unchanged` | PASS | f04025d13462398c4471dbf8b97516d1f92713aed55530bde7e3033ab813b2f3 |
| `main.full.size_unchanged` | PASS | 13935087 |
| `main.full.no_35garaho` | PASS |  |
| `enhanced.exists` | PASS |  |
| `enhanced.size_matches_build_json` | PASS | 19411826 vs 19411826 |
| `enhanced.sha_matches_build_json` | PASS | 59ecbed99aac92cba36689e48ac90d13abb669c2406b6cb232dd69e0adb2ae6c |
| `enhanced.recorded_base_sha` | PASS |  |
| `enhanced.recorded_garaho_sha` | PASS |  |
| `enhanced.zip_testzip` | PASS |  |
| `zip.no_duplicate_entries` | PASS | [] |
| `zip.no_path_traversal` | PASS |  |
| `zip.no_dotfiles` | PASS |  |
| `zip.no_replace` | PASS |  |
| `zip.has_module_prop` | PASS |  |
| `zip.has_readme` | PASS |  |
| `contents.exact_file_set` | PASS | [] |
| `contents.file_count_125` | PASS | 125 |
| `contents.only_expected_added_vs_l4` | PASS | ['system/product/app/35Garaho/35Garaho.apk'] |
| `contents.all_l4_files_byte_identical` | PASS | [] |
| `contents.root_files_identical` | PASS |  |
| `contents.file_modes_preserved` | PASS | [] |
| `contents.no_new_scripts` | PASS |  |
| `contents.35garaho_only_one_path` | PASS | ['system/product/app/35Garaho/35Garaho.apk'] |
| `prop.id_same_as_main` | PASS | kyf42_zhcn_v4 |
| `prop.id_matches_build_json` | PASS |  |
| `prop.version` | PASS | V1-35Garaho |
| `prop.version_code_6` | PASS | 6 |
| `prop.version_code_gt_l4` | PASS |  |
| `prop.author` | PASS |  |
| `prop.name_distinct_from_l4` | PASS | KYF42 中文 完整增强版（内置 35Garaho） |
| `prop.desc_mentions_35garaho` | PASS |  |
| `prop.desc_warns_thirdparty` | PASS |  |
| `prop.only_expected_keys` | PASS | ['author', 'description', 'id', 'name', 'version', 'versionCode'] |
| `readme.changed_vs_l4` | PASS |  |
| `readme.title_enhanced` | PASS |  |
| `readme.version` | PASS |  |
| `readme.warns_not_safety_main` | PASS |  |
| `readme.mentions_35garaho_path` | PASS |  |
| `readme.lists_risk_permissions` | PASS |  |
| `readme.not_default_home` | PASS |  |
| `readme.select_home_instructions` | PASS |  |
| `readme.no_pregrant` | PASS |  |
| `readme.uninstall_removes_garaho` | PASS |  |
| `readme.notes_plusmessage_hardcoded` | PASS |  |
| `readme.plusmessage_is_sms` | PASS |  |
| `readme.plusmessage_no_resign` | PASS |  |
| `readme.keeps_l4_apn_facts` | PASS |  |
| `readme.keeps_l4_trim_facts` | PASS |  |
| `readme.keeps_l4_wallpaper_animation` | PASS |  |
| `readme.no_stale_main_safe_claim` | PASS |  |
| `readme.no_stale_default_garaho_claim` | PASS |  |
| `readme.readme_for_zip_links_ok` | PASS |  |
| `portable_readme.mentions_zip_sha` | PASS |  |
| `portable_readme.mentions_plusmessage` | PASS |  |
| `portable_readme.warns_thirdparty` | PASS |  |
| `portable_readme.says_untested` | PASS |  |
| `garaho.in_zip_byte_identical_to_input` | PASS |  |
| `garaho.sha_expected` | PASS | 4b475f4a31409f1861f16264a8eb31cc92d7eaa6021a2e2d0821a8d4d25dbcc8 |
| `garaho.recorded_in_build_json` | PASS |  |
| `garaho.package_zes_grh` | PASS |  |
| `garaho.version_0_1_0` | PASS |  |
| `garaho.label_35garaho` | PASS |  |
| `garaho.no_native_code` | PASS |  |
| `garaho.expected_permission_set` | PASS | missing=[] extra=[] |
| `garaho.has_INTERNET` | PASS |  |
| `garaho.has_ACCESS_COARSE_LOCATION` | PASS |  |
| `garaho.has_READ_CALENDAR` | PASS |  |
| `garaho.has_SYSTEM_ALERT_WINDOW` | PASS |  |
| `garaho.has_WRITE_SETTINGS` | PASS |  |
| `garaho.has_REQUEST_DELETE_PACKAGES` | PASS |  |
| `garaho.declares_HOME_entry` | PASS |  |
| `garaho.declares_LAUNCHER_entry` | PASS |  |
| `garaho.no_native_libs_in_apk` | PASS | [] |
| `garaho.signature_verifies` | PASS | braryUtil in an unnamed module (file:/Users/vhenss/Library/Android/sdk/build-tools/36.0.0/lib/apksigner.jar) WARNING: Use --enable-native-access=ALL-UNNAMED to  |
| `garaho.original_cert` | PASS |  |
| `garaho.original_cert_dn` | PASS |  |
| `script.customize.sh.identical_to_l4` | PASS |  |
| `script.debloat.list.identical_to_l4` | PASS |  |
| `script.post-fs-data.sh.identical_to_l4` | PASS |  |
| `script.service.sh.identical_to_l4` | PASS |  |
| `script.uninstall.sh.identical_to_l4` | PASS |  |
| `scripts.no_auto_set_default_home` | PASS |  |
| `scripts.no_35garaho_logic` | PASS |  |
| `scripts.no_runtime_permission_grant` | PASS |  |
| `scripts.no_network_tools` | PASS |  |
| `scripts.no_auto_launch` | PASS |  |
| `scripts.no_extra_root_entries` | PASS |  |
| `scripts.service_exits_no_loop` | PASS |  |
| `scripts.post_fs_data_untouched` | PASS |  |
| `scripts.customize_untouched` | PASS |  |
| `scripts.uninstall_untouched` | PASS |  |
| `sums.zip_hash_recorded` | PASS |  |
| `sums.readme_hash_recorded` | PASS |  |
| `build_json.changes_exact` | PASS |  |
| `build_json.added_thirdparty_flag` | PASS |  |
| `build_json.same_id_flag` | PASS |  |
| `build_json.file_count_125` | PASS |  |

