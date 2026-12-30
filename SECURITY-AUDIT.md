# KYF42 V1 主模块 · 安全与隐私审计报告

- 生成时间：2026-12-30 06:25:49 JST
- 结果：**147/147 PASS，0 FAIL**
- 范围：`out/modules-v4/` 四个主模块 zip（L1–L4）；可选的 35Garaho 附加包单列警告，不计入主模块安全声明。
- 方法：静态审计（zip 结构、脚本逐行扫描、APK Manifest 权限、classes.dex 字符串、APN XML、媒体文件）。未对原生 arm 库/内核做动态沙箱分析；主模块不含原生库和第三方 APK。

## 1. 结论（主模块）

- 主模块**不含任何第三方 APK**（35Garaho 已移出）；除 `org.kyf42.locale` / `org.kyf42.safetyfolder` 两个自建 helper 外，其余 110 个 APK 均为**纯资源 RRO，无 classes.dex、无权限**。
- 主模块 APK **没有任何 INTERNET / 短信 / 联系人 / 通话记录 / 定位 / 相机 / 麦克风 / 存储权限**；仅 `org.kyf42.locale` 申请 `CHANGE_CONFIGURATION`、`WRITE_SETTINGS`（用于切换系统语言），`org.kyf42.safetyfolder` 无权限。
- 脚本**不联网、不下载、不上传、不读 logcat、不读 SIM 运营商代码、不读 IMSI/ICCID/手机号/短信/通话/联系人**；无 `curl/wget/nc/ssh` 等命令，无 URL。
- 脚本**无格机/清用户数据/格式化**行为：无 `pm clear`、无 `rm -rf`、无 `dd`、无 `fastboot`、无 `reboot recovery`；APN 重建只删 `telephony.db*` 与 APN 偏好（明确不碰 `mmssms.db` 短信库）。
- 精简层只做 `pm disable-user` / `pm enable` 可逆停用，记录实际停用包；卸载自动恢复，不删除 APK。
- `service.sh` 只负责精简停用/恢复，处理完即退出；**不常驻、无后台监听/轮询**。APN 选择完全交给 Android 原生 TelephonyProvider。
- 模块通过 Magisk 挂载写入 `/product` 文件；不改 boot/vbmeta、不重签/替换系统 APK、不注入系统进程、不安装 Zygisk/LSPosed 模块。

## 2. 每个主模块的审计摘要

| 层 | zip SHA-256 | APK 数 | 含代码 APK | 第三方 APK |
|---|---|---:|---|---|
| L1 仅汉化 | `0293ca38edf63e7b57480df9830b8abbb7b4c087a1d665e2842e7961f921324e` | 107 | org.kyf42.locale | 无 |
| L2 汉化+精简 | `059672d549de1ee2cd45eef030dfeb4cc60ad96992d00fbe9abadb06a4f269e9` | 111 | org.kyf42.safetyfolder, org.kyf42.locale | 无 |
| L3 汉化+精简+APN | `fdfcd33a5e0bc163e5cfc97bfb5b4e3d5a833140a9930aa7ed88ed833119a268` | 111 | org.kyf42.safetyfolder, org.kyf42.locale | 无 |
| L4 汉化+精简+APN+壁纸+开机动画 | `f04025d13462398c4471dbf8b97516d1f92713aed55530bde7e3033ab813b2f3` | 112 | org.kyf42.safetyfolder, org.kyf42.locale | 无 |

## 3. APK 权限扫描

- **L1 仅汉化**：
  - `org.kyf42.locale`：`android.permission.CHANGE_CONFIGURATION`
  - `org.kyf42.locale`：`android.permission.WRITE_SETTINGS`
  - 含代码 APK：org.kyf42.locale；helper dex 未出现网络/隐私字符串（http(s)、okhttp、Socket、content://sms/contacts、getLine1Number、getSubscriberId）。
  - 纯资源 RRO：106 个；无权限。
- **L2 汉化+精简**：
  - `org.kyf42.locale`：`android.permission.CHANGE_CONFIGURATION`
  - `org.kyf42.locale`：`android.permission.WRITE_SETTINGS`
  - 含代码 APK：org.kyf42.safetyfolder, org.kyf42.locale；helper dex 未出现网络/隐私字符串（http(s)、okhttp、Socket、content://sms/contacts、getLine1Number、getSubscriberId）。
  - 纯资源 RRO：109 个；无权限。
- **L3 汉化+精简+APN**：
  - `org.kyf42.locale`：`android.permission.CHANGE_CONFIGURATION`
  - `org.kyf42.locale`：`android.permission.WRITE_SETTINGS`
  - 含代码 APK：org.kyf42.safetyfolder, org.kyf42.locale；helper dex 未出现网络/隐私字符串（http(s)、okhttp、Socket、content://sms/contacts、getLine1Number、getSubscriberId）。
  - 纯资源 RRO：109 个；无权限。
- **L4 汉化+精简+APN+壁纸+开机动画**：
  - `org.kyf42.locale`：`android.permission.CHANGE_CONFIGURATION`
  - `org.kyf42.locale`：`android.permission.WRITE_SETTINGS`
  - 含代码 APK：org.kyf42.safetyfolder, org.kyf42.locale；helper dex 未出现网络/隐私字符串（http(s)、okhttp、Socket、content://sms/contacts、getLine1Number、getSubscriberId）。
  - 纯资源 RRO：110 个；无权限。

## 4. 脚本读写行为清单

- `post-fs-data.sh`：读取模块内 APN 文件并计算 SHA-256；与 `/data/adb/kyf42_apn_v4_sha256` 比较；只在哈希变化时写出空标记并删除 `/data/user_de/0/com.android.providers.telephony/databases/telephony.db*`、`shared_prefs/telephonyprovider.xml`、`preferred-apn*.xml`；如存在 `/data/misc/apns/apns-conf.xml` 则改名为备份；写日志 `/data/adb/kyf42_apn_v4.log`。不碰 `mmssms.db`。
- `service.sh`：等待 `sys.boot_completed`，读取 `debloat.list`、`pm list packages -e` 与停用记录；仅执行 `pm disable-user --user 0` / `pm enable --user 0`、`dpm remove-active-admin`（best effort）；写 `/data/adb/kyf42_debloat_disabled.txt` 与 `/data/adb/kyf42_v1.log`；不含 APN/SIM/logcat 逻辑，退出不常驻。
- `uninstall.sh`：后台等待开机完成后，对记录中的包执行 `pm enable --user 0` 并清理记录；只恢复、不删除用户数据。
- `customize.sh`：只对模块根脚本 `set_perm ... 0755`。
- `debloat.list`：纯文本，10 个 au 包名。
- 无网络命令、无 URL、无 `pm clear`、无 `rm -rf`、无 `dd/fastboot/reboot/recovery`。

## 5. APN / 媒体数据

- APN：`system/product/etc/apns-conf.xml` 共 821 条定义（11 个 MCC，覆盖中国大陆、中国香港特别行政区、中国澳门特别行政区、中国台湾地区及日本、韩国、越南、新加坡、马来西亚、泰国）；纯 XML 数据，无 DTD/脚本。包含公开运营商 APN 的 user/password 字段（运营商公开接入点参数，不是用户个人数据）。
- 动画：`bootanimation.zip`、`shutdownanimation.zip`；壁纸：`Kyf42Wallpapers` RRO（纯资源，无代码/权限）。
- 语言 RRO：105 个，纯资源无代码无权限。

## 6. 可选 35Garaho 附加包（不在主模块 / 不进 GitHub 主仓库）

- 文件：`out/extras/KYF42-35Garaho-optional-module.zip`（5,476,061 B，SHA-256 `7674339bd8191c46008ff1e4dd221bb92a2c906f04dfc70aae38c1561bd936bf`）。
- 包名 `zes.grh`；权限：`android.permission.INTERNET`, `android.permission.SYSTEM_ALERT_WINDOW`, `android.permission.READ_CALENDAR`, `android.permission.ACCESS_COARSE_LOCATION`, `com.android.alarm.permission.SET_ALARM`, `android.permission.WRITE_SETTINGS`, `android.permission.MODIFY_AUDIO_SETTINGS`, `android.permission.ACCESS_NOTIFICATION_POLICY`, `android.permission.ACCESS_WIFI_STATE`, `android.permission.CHANGE_WIFI_STATE`, `android.permission.BLUETOOTH`, `android.permission.BLUETOOTH_ADMIN`, `android.permission.BLUETOOTH_CONNECT`, `android.permission.SET_WALLPAPER`, `android.permission.EXPAND_STATUS_BAR`, `android.permission.REQUEST_DELETE_PACKAGES`, `zes.grh.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`。
- 含 INTERNET 且代码中有天气接口；请把它当作第三方普通 App 评估，不要把它当成“不联网/不读隐私”的主模块一部分。
- 该附加包包含第三方 35Garaho APK，是否再分发请自行确认版权/许可；本项目 GitHub 主仓库不包含它。

## 7. 检查项明细

| 检查项 | 结果 | 说明 |
|---|---|---|
| `zh_only.exists` | PASS |  |
| `zh_only.no_duplicate_entries` | PASS |  |
| `zh_only.no_path_traversal` | PASS |  |
| `zh_only.no_replace` | PASS |  |
| `zh_only.no_dotfiles` | PASS |  |
| `zh_only.root_files_allowlist` | PASS | [] |
| `zh_only.no_forbidden_root_dirs` | PASS |  |
| `zh_only.no_symlink_or_setuid` | PASS | [] |
| `zh_only.service.sh.no_network` | PASS |  |
| `zh_only.service.sh.no_destructive` | PASS |  |
| `zh_only.service.sh.no_privacy_reads` | PASS |  |
| `zh_only.service.sh.no_pm_clear` | PASS |  |
| `zh_only.uninstall.sh.no_network` | PASS |  |
| `zh_only.uninstall.sh.no_destructive` | PASS |  |
| `zh_only.uninstall.sh.no_privacy_reads` | PASS |  |
| `zh_only.uninstall.sh.no_pm_clear` | PASS |  |
| `zh_only.customize.sh.no_network` | PASS |  |
| `zh_only.customize.sh.no_destructive` | PASS |  |
| `zh_only.customize.sh.no_privacy_reads` | PASS |  |
| `zh_only.customize.sh.no_pm_clear` | PASS |  |
| `zh_only.service.debloat_only` | PASS |  |
| `zh_only.service.no_thirdparty_delete` | PASS |  |
| `zh_only.uninstall.restore_only` | PASS |  |
| `zh_only.customize.perm_only` | PASS |  |
| `zh_only.no_unexpected_apk_permissions` | PASS | [] |
| `zh_only.code_apks_only_helpers` | PASS | [{'label': 'system/product/priv-app/Kyf42LocalePicker/Kyf42LocalePicker.apk', 'package': 'org.kyf42.locale'}] |
| `zh_only.helper_dex_no_network_or_privacy_strings` | PASS | [] |
| `zh_only.no_thirdparty_packages` | PASS | ['org.kyf42.locale', 'org.kyf42.zhcn.android', 'org.kyf42.zhcn.com.android.backupconfirm', 'org.kyf42.zhcn.com.android.bips', 'org.kyf42.zhcn.com.android.blu... |
| `zh_only.no_35garaho` | PASS |  |
| `zh_only.no_network_permission_apks` | PASS |  |
| `zh_only.media_only_zip` | PASS |  |
| `zh_trim.exists` | PASS |  |
| `zh_trim.no_duplicate_entries` | PASS |  |
| `zh_trim.no_path_traversal` | PASS |  |
| `zh_trim.no_replace` | PASS |  |
| `zh_trim.no_dotfiles` | PASS |  |
| `zh_trim.root_files_allowlist` | PASS | [] |
| `zh_trim.no_forbidden_root_dirs` | PASS |  |
| `zh_trim.no_symlink_or_setuid` | PASS | [] |
| `zh_trim.service.sh.no_network` | PASS |  |
| `zh_trim.service.sh.no_destructive` | PASS |  |
| `zh_trim.service.sh.no_privacy_reads` | PASS |  |
| `zh_trim.service.sh.no_pm_clear` | PASS |  |
| `zh_trim.uninstall.sh.no_network` | PASS |  |
| `zh_trim.uninstall.sh.no_destructive` | PASS |  |
| `zh_trim.uninstall.sh.no_privacy_reads` | PASS |  |
| `zh_trim.uninstall.sh.no_pm_clear` | PASS |  |
| `zh_trim.customize.sh.no_network` | PASS |  |
| `zh_trim.customize.sh.no_destructive` | PASS |  |
| `zh_trim.customize.sh.no_privacy_reads` | PASS |  |
| `zh_trim.customize.sh.no_pm_clear` | PASS |  |
| `zh_trim.service.debloat_only` | PASS |  |
| `zh_trim.service.no_thirdparty_delete` | PASS |  |
| `zh_trim.uninstall.restore_only` | PASS |  |
| `zh_trim.customize.perm_only` | PASS |  |
| `zh_trim.no_unexpected_apk_permissions` | PASS | [] |
| `zh_trim.code_apks_only_helpers` | PASS | [{'label': 'system/product/app/Kyf42SafetyFolder/Kyf42SafetyFolder.apk', 'package': 'org.kyf42.safetyfolder'}, {'label': 'system/product/priv-app/Kyf42Locale... |
| `zh_trim.helper_dex_no_network_or_privacy_strings` | PASS | [] |
| `zh_trim.no_thirdparty_packages` | PASS | ['org.kyf42.locale', 'org.kyf42.nfpui', 'org.kyf42.safetyfolder', 'org.kyf42.zhcn.android', 'org.kyf42.zhcn.com.android.backupconfirm', 'org.kyf42.zhcn.com.a... |
| `zh_trim.no_35garaho` | PASS |  |
| `zh_trim.no_network_permission_apks` | PASS |  |
| `zh_trim.media_only_zip` | PASS |  |
| `zh_trim_apn.exists` | PASS |  |
| `zh_trim_apn.no_duplicate_entries` | PASS |  |
| `zh_trim_apn.no_path_traversal` | PASS |  |
| `zh_trim_apn.no_replace` | PASS |  |
| `zh_trim_apn.no_dotfiles` | PASS |  |
| `zh_trim_apn.root_files_allowlist` | PASS | [] |
| `zh_trim_apn.no_forbidden_root_dirs` | PASS |  |
| `zh_trim_apn.no_symlink_or_setuid` | PASS | [] |
| `zh_trim_apn.post-fs-data.sh.no_network` | PASS |  |
| `zh_trim_apn.post-fs-data.sh.no_destructive` | PASS |  |
| `zh_trim_apn.post-fs-data.sh.no_privacy_reads` | PASS |  |
| `zh_trim_apn.post-fs-data.sh.no_pm_clear` | PASS |  |
| `zh_trim_apn.service.sh.no_network` | PASS |  |
| `zh_trim_apn.service.sh.no_destructive` | PASS |  |
| `zh_trim_apn.service.sh.no_privacy_reads` | PASS |  |
| `zh_trim_apn.service.sh.no_pm_clear` | PASS |  |
| `zh_trim_apn.uninstall.sh.no_network` | PASS |  |
| `zh_trim_apn.uninstall.sh.no_destructive` | PASS |  |
| `zh_trim_apn.uninstall.sh.no_privacy_reads` | PASS |  |
| `zh_trim_apn.uninstall.sh.no_pm_clear` | PASS |  |
| `zh_trim_apn.customize.sh.no_network` | PASS |  |
| `zh_trim_apn.customize.sh.no_destructive` | PASS |  |
| `zh_trim_apn.customize.sh.no_privacy_reads` | PASS |  |
| `zh_trim_apn.customize.sh.no_pm_clear` | PASS |  |
| `zh_trim_apn.service.debloat_only` | PASS |  |
| `zh_trim_apn.service.no_thirdparty_delete` | PASS |  |
| `zh_trim_apn.pfd.hash_gated` | PASS |  |
| `zh_trim_apn.pfd.only_apn_db_removed` | PASS |  |
| `zh_trim_apn.pfd.no_userdata_wipe` | PASS |  |
| `zh_trim_apn.pfd.rm_line_safe` | PASS | rm -f "$D/databases/telephony.db" \ |
| `zh_trim_apn.pfd.rm_line_safe` | PASS | rm -f "$D/shared_prefs/telephonyprovider.xml" \ |
| `zh_trim_apn.uninstall.restore_only` | PASS |  |
| `zh_trim_apn.customize.perm_only` | PASS |  |
| `zh_trim_apn.no_unexpected_apk_permissions` | PASS | [] |
| `zh_trim_apn.code_apks_only_helpers` | PASS | [{'label': 'system/product/app/Kyf42SafetyFolder/Kyf42SafetyFolder.apk', 'package': 'org.kyf42.safetyfolder'}, {'label': 'system/product/priv-app/Kyf42Locale... |
| `zh_trim_apn.helper_dex_no_network_or_privacy_strings` | PASS | [] |
| `zh_trim_apn.no_thirdparty_packages` | PASS | ['org.kyf42.locale', 'org.kyf42.nfpui', 'org.kyf42.safetyfolder', 'org.kyf42.zhcn.android', 'org.kyf42.zhcn.com.android.backupconfirm', 'org.kyf42.zhcn.com.a... |
| `zh_trim_apn.no_35garaho` | PASS |  |
| `zh_trim_apn.no_network_permission_apks` | PASS |  |
| `zh_trim_apn.apn_xml_wellformed` | PASS | 821 |
| `zh_trim_apn.apn_no_dtd_or_script` | PASS |  |
| `zh_trim_apn.media_only_zip` | PASS |  |
| `full.exists` | PASS |  |
| `full.no_duplicate_entries` | PASS |  |
| `full.no_path_traversal` | PASS |  |
| `full.no_replace` | PASS |  |
| `full.no_dotfiles` | PASS |  |
| `full.root_files_allowlist` | PASS | [] |
| `full.no_forbidden_root_dirs` | PASS |  |
| `full.no_symlink_or_setuid` | PASS | [] |
| `full.post-fs-data.sh.no_network` | PASS |  |
| `full.post-fs-data.sh.no_destructive` | PASS |  |
| `full.post-fs-data.sh.no_privacy_reads` | PASS |  |
| `full.post-fs-data.sh.no_pm_clear` | PASS |  |
| `full.service.sh.no_network` | PASS |  |
| `full.service.sh.no_destructive` | PASS |  |
| `full.service.sh.no_privacy_reads` | PASS |  |
| `full.service.sh.no_pm_clear` | PASS |  |
| `full.uninstall.sh.no_network` | PASS |  |
| `full.uninstall.sh.no_destructive` | PASS |  |
| `full.uninstall.sh.no_privacy_reads` | PASS |  |
| `full.uninstall.sh.no_pm_clear` | PASS |  |
| `full.customize.sh.no_network` | PASS |  |
| `full.customize.sh.no_destructive` | PASS |  |
| `full.customize.sh.no_privacy_reads` | PASS |  |
| `full.customize.sh.no_pm_clear` | PASS |  |
| `full.service.debloat_only` | PASS |  |
| `full.service.no_thirdparty_delete` | PASS |  |
| `full.pfd.hash_gated` | PASS |  |
| `full.pfd.only_apn_db_removed` | PASS |  |
| `full.pfd.no_userdata_wipe` | PASS |  |
| `full.pfd.rm_line_safe` | PASS | rm -f "$D/databases/telephony.db" \ |
| `full.pfd.rm_line_safe` | PASS | rm -f "$D/shared_prefs/telephonyprovider.xml" \ |
| `full.uninstall.restore_only` | PASS |  |
| `full.customize.perm_only` | PASS |  |
| `full.no_unexpected_apk_permissions` | PASS | [] |
| `full.code_apks_only_helpers` | PASS | [{'label': 'system/product/app/Kyf42SafetyFolder/Kyf42SafetyFolder.apk', 'package': 'org.kyf42.safetyfolder'}, {'label': 'system/product/priv-app/Kyf42Locale... |
| `full.helper_dex_no_network_or_privacy_strings` | PASS | [] |
| `full.no_thirdparty_packages` | PASS | ['org.kyf42.locale', 'org.kyf42.nfpui', 'org.kyf42.safetyfolder', 'org.kyf42.zhcn.android', 'org.kyf42.zhcn.com.android.backupconfirm', 'org.kyf42.zhcn.com.a... |
| `full.no_35garaho` | PASS |  |
| `full.no_network_permission_apks` | PASS |  |
| `full.apn_xml_wellformed` | PASS | 821 |
| `full.apn_no_dtd_or_script` | PASS |  |
| `full.media_only_zip` | PASS |  |
| `main.no_35garaho` | PASS |  |

## 8. 声明与边界

- 本报告是静态审计结论，不等于数学意义上的“绝无漏洞”证明；主模块代码量很小、无原生库/无第三方 App，审计覆盖面完整可复现。
- 主模块的翻译/壁纸/动画素材来自对用户自有设备原厂资源的修改或用户提供的素材，版权归原权利人；公开分发前请自行确认再分发权利。
- 35Garaho 可选附加包、ADB 批处理脚本不在“绝对安全主模块”声明范围内（批处理脚本只是普通 `adb shell pm disable-user/enable` 命令，无网络）。
- 复现：`python3 scripts/audit_module_v1.py`。
