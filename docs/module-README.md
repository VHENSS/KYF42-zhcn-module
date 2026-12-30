# KYF42 中文 V1 · 四层 Magisk 模块

> 作者：**VHENSS&大肥鱼**　版本：**V1**（versionCode 5）　模块 ID：`kyf42_zhcn_v4`

> 主模块不提供 root；需要先完成 root（Magisk 正常可用）。四个版本共用同一模块 ID，**只能安装一个**；安装另一层会替换当前层。
> **主模块不含任何第三方 APK**；35Garaho 已移出主模块，只保留为单独可选附加包（见 `out/extras/`，不进 GitHub 主仓库）。

## 1. 交付文件

校验文件：本目录 `SHA256SUMS`；离线校验：`validation-v4.md`（223/223 PASS）；安全审计：`../../report/security-audit-v1.md`（147/147 PASS）。

| 层 | 文件 | 字节 | SHA-256 |
|---|---|---:|---|
| L1 仅汉化 | `KYF42-zhcn-V1-zh-only-module.zip` | 3,314,715 | `0293ca38edf63e7b57480df9830b8abbb7b4c087a1d665e2842e7961f921324e` |
| L2 汉化+精简 | `KYF42-zhcn-V1-zh-trim-module.zip` | 3,343,950 | `059672d549de1ee2cd45eef030dfeb4cc60ad96992d00fbe9abadb06a4f269e9` |
| L3 汉化+精简+APN | `KYF42-zhcn-V1-zh-trim-apn-module.zip` | 3,362,405 | `fdfcd33a5e0bc163e5cfc97bfb5b4e3d5a833140a9930aa7ed88ed833119a268` |
| L4 汉化+精简+APN+壁纸+开机动画（原厂桌面） | `KYF42-zhcn-V1-full-module.zip` | 13,935,087 | `f04025d13462398c4471dbf8b97516d1f92713aed55530bde7e3033ab813b2f3` |
| APN 源文件（已含在 L3/L4） | `apns-conf.xml` | 170,837 | `710b7e54982ac61025775159d95e3f479e0fbabcf0827099c2a32ca1ac005cb4` |

### 四层各包含什么

| 内容 | L1 仅汉化 | L2 汉化+精简 | L3 汉化+精简+APN | L4 完整（原厂桌面） |
|---|---|---|---|---|
| 105 个翻译 RRO（每包简/台/港/澳四地区） | ✅ | ✅ | ✅ | ✅ |
| 六语言选择器 + NFP 语言入口 | ✅ | ✅ | ✅ | ✅ |
| au 入口精简 / 安全文件夹 helper / P2 动画默认值 | — | ✅ | ✅ | ✅ |
| 自动停用核心 10 个 au 包（可逆） | — | ✅ | ✅ | ✅ |
| 强化 APN 库 + APN 库哈希变化时自动重建 | — | — | ✅ | ✅ |
| 壁纸 RRO + 开机/关机动画 | — | — | — | ✅ |
| 第三方桌面 | — | — | — | 无（保留原厂 AfpHome） |

- 逐层增量：L1→L2 加 3 个精简 RRO + 安全文件夹 helper + `debloat.list`；L2→L3 加 `apns-conf.xml` + `post-fs-data.sh`；L3→L4 加 2 个动画与壁纸 RRO。其余同名文件逐字节相同。
- 所有层都有 `service.sh` / `uninstall.sh`：精简层负责停用并记录核心 au 包；L1 不含精简层，但会恢复此前被精简层停用的包。

## 2. 汉化与语言

- 105 个翻译 RRO，每包含 `values-zh-rCN / values-zh-rTW / values-zh-rHK / values-zh-rMO` 四套；四地区逐包资源计数一致，合计各 46,051 个 locale 资源条目。
- 按键语言选择器 `org.kyf42.locale`：日本語 / 简体中文（中国大陆）/ 繁體中文（中國台灣）/ 繁體中文（中國香港）/ 繁體中文（中國澳門）/ English。
- NFP Language 行 RRO 指向该选择器；选择器只需 `CHANGE_CONFIGURATION`、`WRITE_SETTINGS` 权限（product privapp + hiddenapi 白名单已包含）。
- 翻译覆盖原厂已有界面资源；系统更新后新增/改名的资源可能保持日/英文等原文，不保证自动翻译。

## 3. 精简层

- 入口精简：AfpHome 隐藏 01 au Smart Pass / 02 My au / 03 au PAY 主菜单与自定义菜单入口；NFP 隐藏 au ID 入口；安全文件夹只显示「灾害预警」「数据备份与恢复」两项（helper `org.kyf42.safetyfolder`，无权限）。
- 自动停用核心 10 个 au 包（`debloat.list`）：`com.kddi.selfcare.client`、`com.kddi.selfcare.external`、`jp.co.optim.oru`、`com.au.android.safetynavi.client`、`com.trendmicro.tmmssuite.oemkddi.jp`、`com.tobila.tobilaphone.mobile.android.au`、`com.kddi.afp.safetyaccess`、`com.navitime.local.audrive`、`com.navitime.local.naviwalk`、`com.kddi.android.au_wifi_connect_f`。
- 只停用当前仍启用的包，并记录到 `/data/adb/kyf42_debloat_disabled.txt`（不会改动用户自己已停用的包）。
- 恢复方式：卸载模块（`uninstall.sh` 自动恢复）／安装 L1／创建 `/data/adb/kyf42_debloat_off` 后重启（恢复并跳过停用）。
- 可选组 9 包（au Market、SmartPass、My au、au PAY、邮件等）**默认不动**。需要时用 `out/adb-scripts/` 里的简单批处理/Shell 脚本（纯 `adb shell pm ...`，不再是打包工具包）。注意 Mamoru 的部分备份功能可能依赖 au Market。

## 4. 强化 APN 库（原生选择，无 SIM/页面监听）

- **821 条 APN 定义**，覆盖 11 个 MCC（按技术编号）：
  - 中国大陆 460：141 条；中国香港特别行政区 454：179 条；中国澳门特别行政区 455：44 条；中国台湾地区 466：60 条；
  - 日本 440/441：140 条；韩国 450：47 条；越南 452：36 条；新加坡 525：43 条；马来西亚 502：67 条；泰国 520：57 条。
  - 也就是：**中国大陆、中国香港特别行政区、中国澳门特别行政区、中国台湾地区（两岸三地），以及日本、韩国、越南、新加坡、马来西亚、泰国**的主要运营商与可获得的 MVNO 条目。
- 来源：AOSP main、LineageOS 22.1、AOSP 10/15、device/sample 的 APN 列表，加上同运营商别名 MNC 与官方资料（Y!mobile v6、Soracom、Circles.Life、Tune Talk、HKBN）；详见 `../../report/apn-v4-expansion.md`。
- **APN 选择完全交给 Android 原生 TelephonyProvider**：它按 SIM 的 MCC/MNC 在 `/product/etc/apns-conf.xml` 匹配。模块不监听 SIM、不读 logcat、不参与选 APN、不常驻后台。
- **APN 数据库只在需要时重建一次**：`post-fs-data.sh` 比较模块内 APN 文件 SHA-256 与 `/data/adb/kyf42_apn_v4_sha256`；仅首次安装或 APN 文件更新时清理旧 `telephony.db*` 与 APN 偏好（**不碰 `mmssms.db` 短信/彩信**），让系统重新导入；相同 APN 文件再次开机跳过。实测首次安装/重置后重建为 801 行，第二次重启不再清理。
- 821 条定义在实机 `telephony.db` 为 **801 行**：TelephonyProvider 的 SQLite 去重约束会把少量同一 `numeric/apn/type/mmsc...` 的重复定义合并（例如同一 APN 的旧/新来源），所有 XML 条目的 `numeric+apn+type` 在库中均存在。
- 共享 MCC/MNC 的 MVNO（如 440-10 ahamo/IIJmio、440-20 SoftBank/LINEMO、440-51 au/povo/IIJmio）可能仍需在 APN 列表手动选一次；多数情况系统按库自动选 default APN。
- 未找到公开 APN 的小众 MVNO（如中国香港 454-11/22/24、中国台湾地区 466-09/10/12、日本 440-05/09、441-00/205、韩国 450-01、新加坡 525-12、马来西亚 502-157、泰国 520-09）未强行编造；详见 `report/apn-v4-expansion.md`。
- Kyocera APN 设置页若因旧页面/旧订阅显示“无 APN”：退出该页面后从 设置 → 移动网络 → 接入点名称 重新进入即可；这是设置页显示问题，不影响原生数据 APN 选择。从设置进入时系统会传当前卡的订阅。
- APN 只负责数据接入点；频段、VoLTE/IMS、5G 能力由基带与 CarrierConfig 决定。

## 5. L4 桌面/壁纸/动画

- **保留原厂 AfpHome 桌面**；主模块不预装第三方桌面。
- 壁纸 RRO `Kyf42Wallpapers`（20 张壁纸 + 缩略图，覆盖原厂壁纸槽位）。
- 开机/关机动画：`/product/media/bootanimation.zip`、`/product/media/shutdownanimation.zip`。
- **35Garaho（ZESLauncher）已移出主模块**，单独放在 `out/extras/KYF42-35Garaho-optional-module.zip`（不进 GitHub 主仓库）。它申请 INTERNET、定位、日历、悬浮窗、WRITE_SETTINGS 等权限且代码含天气接口，**不属于主模块“不联网、不读隐私”的范围**；详见 `out/extras/README-35Garaho.md`。

## 6. 安全与隐私（主模块）

- 安全审计 **147/147 PASS**（`report/security-audit-v1.md`，可复现脚本 `scripts/audit_module_v1.py`）。
- 主模块 112 个 APK（L4）：除 `org.kyf42.locale`（仅 `CHANGE_CONFIGURATION`、`WRITE_SETTINGS`）与 `org.kyf42.safetyfolder`（无权限）两个自建 helper 外，其余 110 个为纯资源 RRO，**无代码、无权限**。
- **没有任何 INTERNET / 短信 / 联系人 / 通话记录 / 定位 / 相机 / 麦克风 / 存储权限**；主模块不含第三方 APK、不含原生 `.so`、无 Zygisk/LSPosed。
- 脚本不联网、不下载、不上传、不读 logcat、不读 SIM 运营商代码、不读 IMSI/ICCID/手机号/短信/通话/联系人；无网络命令/URL。
- 无 `pm clear`、无 `rm -rf`、无 `dd`、无 `fastboot`、无 `reboot recovery`、不格式化、不格机；不删除用户数据。
- `service.sh` 只做精简停用/恢复（`pm disable-user` / `pm enable` / best-effort `dpm remove-active-admin`），处理完退出，不常驻；不含 APN/界面监听逻辑。
- `post-fs-data.sh` 仅写 `/data/adb/kyf42_*` 标记/日志；APN 变化时只删 `telephony.db*` 与 APN 偏好，明确不碰 `mmssms.db`。
- 模块不修改系统 APK、不重签系统 APK、不改 boot/vbmeta；只通过 Magisk 向 `/product` 挂载模块文件。
- 详细读写清单与检查项见安全审计报告。

## 7. 安装、切换、卸载

1. 确认 Magisk 正常；旧 ID 模块（`kyf42_zhcn_v4_base` / `kyf42_zhcn_v4_full`）先卸载。
2. Magisk App → 模块 → 从本地安装 → 选择对应层的 zip → 重启。
3. 切换层：直接安装另一层 zip → 重启（同一模块 ID 自动替换）。L4→L1 会自动恢复精简停用的包。
4. 卸载：Magisk App 移除模块 → 重启；`uninstall.sh` 会恢复精简停用的包；APN 源库随模块卸载消失，已导入的 `telephony.db` 可保留条目，可在系统 APN 设置“重置为默认设置”或清除 APN 数据库后恢复原厂库。

日志与开关：
- 服务日志 `/data/adb/kyf42_v1.log`；APN 重建日志 `/data/adb/kyf42_apn_v4.log`；APN 标记 `/data/adb/kyf42_apn_v4_sha256`。
- 关闭精简停用并恢复：创建 `/data/adb/kyf42_debloat_off` 后重启。
- 已停用包记录：`/data/adb/kyf42_debloat_disabled.txt`。

## 8. 系统更新兼容性

- 翻译/资源 RRO：已存在且资源名未变的条目在组件更新后通常继续生效；更新新增/改名的字符串可能保持原文，不保证自动翻译。若组件包名/Activity 改名或移除，对应入口可能失效；模块不修改系统 APK，一般不会因此无法开机。
- APN 源库：模块静态写入 APN 文件；系统更新若改变 APN 路径、TelephonyProvider 数据库格式或选择规则，需要更新模块。更新后新系统新增的运营商 APN 不会自动并入本模块的库。
- 精简清单基于当前固件包名；更新后新增 au 包不会自动停用，不存在的包自动跳过；可用 `kyf42_debloat_off` 或 L1/L2 关闭。
- 系统 OTA 可能需要原厂 boot/恢复、可能清除 root；模块不含 root，也不改 boot/vbmeta；升级前请备份并确认能重新获取 root。
- 该模块不是“永久兼容未来所有系统版本”的保证；它是非侵入式 RRO/APN 数据层，最坏情况是部分翻译/功能失效，不会修改系统 APK 或破坏分区。

## 9. 已知限制

- 小众 MVNO APN 缺口、共享 MNC MVNO 手动选择、APN 仅数据接入、VoLTE/IMS/5G 依赖基带/CarrierConfig。
- 821 条 APN 并非每条都经过实卡验证；已实机验证中国电信 46011（CTNET 自动选中）与中国联通 46001 卡（CUNET 自动选中）和换卡后原生重建。
- 繁体译文由工具转换 + 术语修正，不等于人工母语审校；iWnnIME 无中文拼音输入。
- Kyocera APN 设置页旧页面/无 `sub_id` 入口的“无 APN”属于设置页显示问题，需退出重进；模块不监听界面。
- 主模块保留原厂桌面；想用 35Garaho 需自行安装 `out/extras/` 可选附加包，并自行评估其权限/联网/版权。
- **实机验证范围**：仅在一台 KYF42（`1.141PR.0140.a`，已解锁、原厂固件 + Magisk 31.1 root）上完成实机验证；不是未改动的锁机，未在第二台 KYF42 或装过 PonyDroidOS 的机器上重复安装测试。完整实机验证针对最终 L4；L1–L3 以离线校验与共享组件验证为主，未逐层单独完整复测。APN 实卡仅验证中国电信 46011 与中国联通 46001。

## 10. 版权与使用声明

- 本模块为非官方项目，与 KYOCERA / au 等权利人无关联。原厂界面资源、壁纸、动画等的版权归原权利人；翻译覆盖、壁纸替换、动画等素材来自对用户自有设备的修改或用户提供素材，仅供个人学习、备份与互操作使用；公开分发前请自行确认当地法律与权利人许可。
- 主模块的原创脚本、审计/校验工具与 helper 应用源码以 MIT 许可提供（见 GitHub 仓库 `LICENSE`/`NOTICE.md`）；原厂衍生素材不主张版权，也不包含任何原厂 APK/系统镜像/root 镜像。
