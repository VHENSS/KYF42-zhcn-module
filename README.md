# KYF42 中文 V1 · 四层 Magisk 模块（强化 APN 库 / 安全绿色版）

> 作者：**VHENSS&大肥鱼**　版本：**V1**（versionCode 5）　模块 ID：`kyf42_zhcn_v4`

适用于 **KYF42**（京瓷安卓按键机，测试固件 `1.141PR.0140.a`，Android 10，Magisk 31.1）。本仓库 `main` 分支包含**模块相关文件**：四个安全主模块 zip、APN 源文件、文档、审计/校验工具、helper 源码和几个简单 adb 批处理脚本。**安全主模块（L1–L4）不含任何第三方 APK**；另有独立 Release [`v1-enhanced`](https://github.com/VHENSS/KYF42-zhcn-module/releases/tag/v1-enhanced) 提供“L4 + 内置第三方 35Garaho”的增强版 zip（不在 `main` 分支、**不属于安全主模块声明**，详见下文）。本仓库不包含任何系统镜像、root 镜像、固件或 EDL 备份。

> 非官方项目，与 KYOCERA / au 等权利人无关联；仅供个人学习、备份与互操作使用。使用前请阅读 [安全与隐私](#安全与隐私) 与 [NOTICE](NOTICE.md)。

## 下载（主模块）

> GitHub Release（推荐下载）：[`v1`](https://github.com/VHENSS/KYF42-zhcn-module/releases/tag/v1)。Release 附件与下方 `modules/` 中文件逐字节相同。

| 层 | 文件 | 字节 | SHA-256 |
|---|---|---:|---|
| L1 仅汉化 | [`KYF42-zhcn-V1-zh-only-module.zip`](modules/KYF42-zhcn-V1-zh-only-module.zip) | 3,314,715 | `0293ca38edf63e7b57480df9830b8abbb7b4c087a1d665e2842e7961f921324e` |
| L2 汉化+精简 | [`KYF42-zhcn-V1-zh-trim-module.zip`](modules/KYF42-zhcn-V1-zh-trim-module.zip) | 3,343,950 | `059672d549de1ee2cd45eef030dfeb4cc60ad96992d00fbe9abadb06a4f269e9` |
| L3 汉化+精简+APN | [`KYF42-zhcn-V1-zh-trim-apn-module.zip`](modules/KYF42-zhcn-V1-zh-trim-apn-module.zip) | 3,362,405 | `fdfcd33a5e0bc163e5cfc97bfb5b4e3d5a833140a9930aa7ed88ed833119a268` |
| L4 完整（原厂桌面） | [`KYF42-zhcn-V1-full-module.zip`](modules/KYF42-zhcn-V1-full-module.zip) | 13,935,087 | `f04025d13462398c4471dbf8b97516d1f92713aed55530bde7e3033ab813b2f3` |
| APN 源文件 | [`apns-conf.xml`](modules/apns-conf.xml) | 170,837 | `710b7e54982ac61025775159d95e3f479e0fbabcf0827099c2a32ca1ac005cb4` |

校验：`cd modules && sha256sum -c SHA256SUMS`（macOS 用 `shasum -a 256 -c SHA256SUMS`）。

四层共用同一模块 ID，**只能安装一个**；安装另一层会替换当前层。

### 完整增强版（内置 35Garaho，可选，非安全主模块）

> GitHub Release：[`v1-enhanced`](https://github.com/VHENSS/KYF42-zhcn-module/releases/tag/v1-enhanced)。该版本**仅**在 Release 附件中提供，不放进 `main` 分支 `modules/`，也不属于 L1–L4 安全主模块。

| 版本 | 文件 | 字节 | SHA-256 |
|---|---|---:|---|
| L4 + 内置 35Garaho（增强版） | `KYF42-zhcn-V1-full-35garaho-module.zip` | 19,411,826 | `59ecbed99aac92cba36689e48ac90d13abb669c2406b6cb232dd69e0adb2ae6c` |

- 增强版 = **L4 完整模块 + 35Garaho 原 APK**；相对 L4 仅改 `module.prop`、`README.md`，并新增 `system/product/app/35Garaho/35Garaho.apk`（与输入 APK 逐字节一致、原签名未改）。其余 L4 文件逐字节相同。
- 模块 ID 仍是 `kyf42_zhcn_v4`，`version=V1-35Garaho`、`versionCode=6`；它与 L1–L4 互斥，安装后替换 L4；改装 L4 即移除 35Garaho。
- **不设默认桌面、不预授权、不自动启动**；原厂 AfpHome 保留，按 Home 键或到“默认应用→主屏幕应用”里自行选择。
- **⚠️ 35Garaho 是第三方应用**，申请 INTERNET、粗略定位、读取日历、悬浮窗、`WRITE_SETTINGS`、`REQUEST_DELETE_PACKAGES`、蓝牙/Wi-Fi、设备管理器接收器等权限，代码内含天气接口。使用即表示你自行评估并承担其行为与许可风险；不需要第三方应用请用 L4。
- 增强版离线校验 **114/114 PASS**（[`docs/validation-enhanced.md`](docs/validation-enhanced.md)）；**尚未在真机完整测试**，请自行决定是否安装。

## 四层功能

| 内容 | L1 仅汉化 | L2 汉化+精简 | L3 汉化+精简+APN | L4 完整（原厂桌面） |
|---|---|---|---|---|
| 105 个翻译 RRO（每包简/台/港/澳四地区） | ✅ | ✅ | ✅ | ✅ |
| 六语言选择器 + NFP 语言入口 | ✅ | ✅ | ✅ | ✅ |
| au 入口精简 / 安全文件夹 2 项 / P2 动画默认值 | — | ✅ | ✅ | ✅ |
| 自动停用核心 10 个 au 包（可逆） | — | ✅ | ✅ | ✅ |
| 强化 APN 库（821 条定义）+ APN 哈希变化时重建 | — | — | ✅ | ✅ |
| 壁纸 RRO + 开机/关机动画 | — | — | — | ✅ |
| 第三方桌面 | — | — | — | 无（保留原厂 AfpHome） |

- 逐层增量：L1→L2 加 3 个精简 RRO + 安全文件夹 helper + `debloat.list`；L2→L3 加 `apns-conf.xml` + `post-fs-data.sh`；L3→L4 加 2 个动画与壁纸 RRO。其余同名文件逐字节相同。
- 汉化：105 个包，每包含 `zh-rCN / zh-rTW / zh-rHK / zh-rMO` 四套资源；四地区逐包条目数量一致，合计各 46,051 个 locale 资源条目。语言选择器六项：日本語 / 简体中文（中国大陆）/ 繁體中文（中國台灣）/ 繁體中文（中國香港）/ 繁體中文（中國澳門）/ English。
- 精简：隐藏 AfpHome 的 01 au Smart Pass / 02 My au / 03 au PAY 入口、NFP 的 au ID 入口；安全文件夹只留「灾害预警」「数据备份与恢复」；自动停用核心 10 个 au 包，记录到 `/data/adb/kyf42_debloat_disabled.txt`。卸载模块、切到 L1、或创建 `/data/adb/kyf42_debloat_off` 后重启都会恢复。可选组 9 包默认不动，见 [`adb-scripts/`](adb-scripts/README.txt)。
- L4 保留原厂 AfpHome 桌面，只增加壁纸 RRO 与开机/关机动画。

## ＋メッセージ(SMS) 为什么没有翻译

- `＋メッセージ(SMS)` 就是 KYF42 自带的**短信/彩信应用**（包名 `com.kddi.android.cmail`，APK 名 `PlusMessage.apk`，界面里常称 PlusMessage）。
- 它显示在官方「電話・メール」菜单/应用列表里的名称，来自 APK Manifest 的 `<application android:label="＋メッセージ(SMS)">`。这是**写死的字面量**，不是 `@string/app_name` 之类的字符串资源引用；APK 中虽然存在可翻译的 `string/app_name`（`+Message` / `＋メッセージ`），但 Manifest 没有引用它。
- RRO 只能覆盖目标应用的**资源**（如 `string/app_name`、布局、颜色），**不能修改 Manifest 属性里的字面量标签**。因此现有 RRO 已把 `string/app_name` 译为“信息/資訊”，界面内文也已汉化，但桌面入口/应用信息里仍会显示日文 `＋メッセージ(SMS)`——这不是模块漏翻，也不是资源名写错，而是 RRO 机制本身做不到。
- 要改这个名称，只能修改 `PlusMessage.apk` 的 Manifest 并**重新签名**，再用 Magisk 覆盖系统 APK。重签会改变系统应用签名，可能影响该应用自身的签名权限、数据/KeyStore 与后续系统更新兼容性；为保持系统 APK 原签名、避免数据与兼容风险，**本模块不修改、不重签任何系统 APK**，这个名称保持原样。界面里其他能由资源翻译的文字仍正常汉化。

## 强化 APN 库（完全走 Android 原生逻辑）

- **821 条 APN 定义**，覆盖 11 个 MCC：
  - 中国大陆 460（141 条）、中国香港特别行政区 454（179 条）、中国澳门特别行政区 455（44 条）、中国台湾地区 466（60 条）；
  - 日本 440/441（140 条）、韩国 450（47 条）、越南 452（36 条）、新加坡 525（43 条）、马来西亚 502（67 条）、泰国 520（57 条）。
  - 即：**中国大陆、中国香港特别行政区、中国澳门特别行政区、中国台湾地区（两岸三地），以及日本、韩国、越南、新加坡、马来西亚、泰国**的主要运营商与可获得的 MVNO 条目。
- **不自己实现选网逻辑**：模块只把合并后的 APN 写入手机原本的 APN 源文件 `/product/etc/apns-conf.xml`；**Android 原生 TelephonyProvider** 按 SIM 的 MCC/MNC 自动匹配、导入 `telephony.db`、自动选 `default` APN。插卡/换卡后，只要该运营商在库里，数据 APN 就由系统原生逻辑处理，无需手动输入 APN。
- **没有 SIM 监听/页面监听**：模块不读 logcat、不读 `gsm.sim.operator.numeric`、不启动常驻服务、不做 APN 页面自动刷新。`service.sh` 只负责精简层的停用/恢复，处理完即退出。
- **一次性重建**：`post-fs-data.sh` 仅在 APN 文件哈希变化（首次安装/更新）时清理旧 `telephony.db*` 与 APN 偏好（**不碰 `mmssms.db` 短信/彩信**），之后相同文件重启跳过。
- **821 条定义 vs 801 行数据库**：TelephonyProvider 的 SQLite 唯一约束会合并少量同 `numeric/apn/type/mmsc/...` 的重复定义，实机导入 801 行；所有 XML 条目的 `numeric+apn+type` 在库中均存在。
- 来源：AOSP main、LineageOS 22.1、AOSP 10/15、device/sample，加同运营商别名 MNC 与官方资料（Y!mobile v6、Soracom、Circles.Life、Tune Talk、HKBN）。完整覆盖、别名、来源与缺口见 [`docs/apn-v4-expansion.md`](docs/apn-v4-expansion.md)。
- 已知边界：共享 MCC/MNC 的 MVNO（440-10 ahamo/IIJmio、440-20 SoftBank/LINEMO、440-51 au/povo/IIJmio 等）有时仍需在 APN 列表手动选一次；未找到公开 APN 的小众 MVNO 未编造（缺口见 APN 报告）；APN 只解决数据接入点，频段/VoLTE/IMS/5G 由基带与 CarrierConfig 决定；Kyocera APN 设置页若因旧页面显示“无 APN”，退出后从系统设置重新进入即可。

## 安全与隐私

主模块（L1–L4）经静态安全审计 **147/147 PASS**（[`SECURITY-AUDIT.md`](SECURITY-AUDIT.md)，可复现脚本 [`source/tools/audit_module_v1.py`](source/tools/audit_module_v1.py)）：

- **不含第三方 APK**：35Garaho 已移出主模块；主模块只有自建 helper（`org.kyf42.locale`、`org.kyf42.safetyfolder`）和纯资源 RRO。独立 Release 的“完整增强版”内置 35Garaho，**不属于**本安全声明，详见 [`NOTICE.md`](NOTICE.md)。
- **APK 权限**：L4 共 112 个 APK，其中 110 个是纯资源 RRO（无 `classes.dex`、无权限）；`org.kyf42.safetyfolder` 无权限；`org.kyf42.locale` 仅 `CHANGE_CONFIGURATION`、`WRITE_SETTINGS`（切换系统语言所需）。**没有任何 INTERNET / 短信 / 联系人 / 通话记录 / 定位 / 相机 / 麦克风 / 存储权限**。
- **脚本不联网**：无 `curl/wget/nc/ssh`、无 URL、无下载/上传；无原生库、无 Zygisk/LSPosed。
- **不收集/不读取用户信息**：不读 logcat、不读 SIM 运营商代码、不读 IMSI/ICCID/手机号/短信/通话/联系人；`service.sh` 只读取包启用状态/记录用于精简停用与恢复，处理完退出、不常驻。
- **无格机/破坏行为**：无 `pm clear`、无 `rm -rf`、无 `dd`、无 `fastboot`、无 `reboot recovery`、不格式化、不删除用户数据；APN 重建只删 `telephony.db*` 与 APN 偏好，明确保留 `mmssms.db`。
- **只写系统相关内容**：通过 Magisk 向 `/product` 挂载模块文件；不改/不重签系统 APK、不改 boot/vbmeta；精简层只做 `pm disable-user`（可逆），并记录/恢复。
- 边界说明：静态审计不等于数学意义上的“绝无漏洞”证明，但主模块代码量小、无第三方 App、无原生库，覆盖面完整可复现；原厂衍生素材版权归原权利人（见 [NOTICE](NOTICE.md)）。

## 实机验证（2026-12-30）

- 中国电信 46011：`APN_NAME_CTNET` 自动选中（20 条 46011 记录）；中国联通 46001：`APN_NAME_CUNET` 自动选中。
- **移除模块 → 清空 APN 数据库与偏好并重启 → 原厂 27 条 → 重装模块 → 自动重建 801 条**：全流程正常；短信库未动。
- 移除模块时 10 个停用包全部恢复；切到 L1 也自动恢复。
- 安全文件夹闪退已修复（之前 D8 漏打包 `SafetyFolderActivity$Entry` 等内部类；已改为打包全部 class 并加校验），现正常显示 2 项。
- 最终 APN 文件更新（112→821 条）首次重启自动清库重建 801 行；第二次重启跳过。
- 详见 [`docs/apn-v4-device-test.md`](docs/apn-v4-device-test.md)。
- **测试范围**：以上实机验证只在 **1 台 KYF42**（build `1.141PR.0140.a`，已解锁、原厂固件 + Magisk 31.1 root）上完成；它不是未改动的锁机，也没有在第二台 KYF42 或装过 PonyDroidOS 的机器上重复安装测试。完整实机验证针对最终 L4；L1–L3 以离线校验和共享组件验证为主，未逐层单独做完整实机复测。APN 实卡仅验证中国电信 46011 与中国联通 46001。

离线校验 **223/223 PASS**（[`docs/validation-v4.md`](docs/validation-v4.md)）：四层内容/哈希、105 RRO 四地区计数、精简清单、APN 821 条、helper 内部类、脚本逻辑等。

## 安装 / 切换 / 卸载

1. 确认已 root、Magisk 可用；若装过旧 ID（`kyf42_zhcn_v4_base` / `kyf42_zhcn_v4_full`）先卸载；不要与 v3 模块同装。
2. Magisk App → 模块 → 从本地安装 → 选择对应层 zip → 重启。
3. 切换层：直接安装另一层 zip → 重启（同一 ID 自动替换）。
4. 卸载：Magisk App 移除模块 → 重启；`uninstall.sh` 恢复精简停用的包。APN 源库随模块卸载消失；系统 APN 设置“重置为默认设置”或清除 APN 数据库后可回原厂 27 条。

日志/开关：
- `/data/adb/kyf42_v1.log`（精简服务日志）、`/data/adb/kyf42_apn_v4.log`（APN 重建日志）、`/data/adb/kyf42_apn_v4_sha256`（APN 标记）。
- `/data/adb/kyf42_debloat_off`：跳过精简停用并恢复已停用包。
- `/data/adb/kyf42_debloat_disabled.txt`：精简层实际停用记录。

## 系统更新兼容性

- **翻译/资源 RRO**：系统组件更新后，已存在且资源名不变的条目通常继续生效；新增或改名的字符串可能保持日/英文等原文，不保证自动翻译。组件包名/Activity 改名或移除时，对应入口可能失效；模块不修改系统 APK，最坏是部分翻译/入口失效，一般不会因此无法开机。
- **APN**：模块静态写入 APN 源库；系统更新若改变 APN 路径、TelephonyProvider 数据库格式或选择规则，需要更新模块；新系统新增的运营商 APN 不会自动并入本库。
- **精简**：清单基于当前固件包名；更新后新增 au 包不会自动停用，已不存在的包自动跳过；可用 `kyf42_debloat_off` 或 L1/L2 关闭。
- **OTA/root**：系统 OTA 可能需要原厂 boot/恢复、可能清除 root；模块不含 root，也不改 boot/vbmeta。升级前请备份并确认能重新取得 root。
- 长期使用建议：保留本仓库的 zip 与 `source/`，系统大版本升级后先看 APN/精简/资源是否仍匹配；需要时再更新模块。不存在“永久兼容所有未来系统”的保证。

## 可选：35Garaho 第三方桌面

主模块（L1–L4）**不包含** 35Garaho（ZESLauncher）。它申请 INTERNET、定位、日历、悬浮窗、`WRITE_SETTINGS`、`REQUEST_DELETE_PACKAGES`、设备管理器等权限，代码内包含天气接口（open-meteo、openweathermap、seniverse、JMA）。这不属于“不联网、不读隐私”的主模块范围。

如确实需要内置 35Garaho，可在独立 Release [`v1-enhanced`](https://github.com/VHENSS/KYF42-zhcn-module/releases/tag/v1-enhanced) 下载“完整增强版”（L4 + 原样内置的 35Garaho：不设默认桌面、不预授权、不自动启动，原厂 AfpHome 保留）。该增强版是明确标注的可选第三方合集，**不属于 L1–L4 安全主模块**；35Garaho 的权利与许可归原作者，原 APK 未修改，详见 [`NOTICE.md`](NOTICE.md)。原厂 AfpHome 始终保留。

## 仓库内容（仅模块相关）

```
modules/          四个主模块 zip + apns-conf.xml + SHA256SUMS
docs/             模块说明、APN 覆盖报告、离线校验、实机验证、截图
adb-scripts/      可选 au 组 9 包的简单 adb 批处理/Shell（非工具包）
source/           module-scripts / helper 源码 / audit+validate 工具 / APN 生成器
SECURITY-AUDIT.md 主模块安全与隐私审计（147/147 PASS）
SECURITY.md       漏洞/隐私声明
NOTICE.md         版权与第三方/素材声明
LICENSE           原创代码 MIT（素材范围见 NOTICE）
CHANGELOG.md      V1 变更
```

**不包含**：`system.img`、`product.img`、`boot`/`recovery`/Magisk root 镜像、原厂固件/OTA、EDL 整盘备份、旧 v3 镜像/工具包、任何用户数据。`main` 分支不存放 `35Garaho.apk`；只有明确标注的增强版 Release 附件中包含原样打包的 `35Garaho.apk`。

## 许可与声明

- 原创脚本、审计/校验工具与 helper 源码：MIT（[`LICENSE`](LICENSE)）。
- 原厂界面资源、壁纸、动画、商标等版权归原权利人；翻译覆盖、壁纸替换、动画等素材来自对用户自有设备的修改或用户提供素材，仅供个人学习、备份与互操作使用；公开再分发前请自行确认当地法律与权利人许可。详见 [`NOTICE.md`](NOTICE.md)。
- 使用本模块即表示你理解：这是非官方修改，可能影响保修/OTA/系统稳定性；作者不对数据丢失、设备损坏或第三方应用行为负责。请先备份。
