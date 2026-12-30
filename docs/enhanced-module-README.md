# KYF42 中文 · 完整增强版（内置 35Garaho）

> 版本：**V1-35Garaho**（versionCode 6）　作者：**VHENSS&大肥鱼**　离线构建时间：2026-12-30T06:21:27Z

## 文件

| 文件 | 大小（字节） | SHA-256 |
|---|---:|---|
| [`KYF42-zhcn-V1-full-35garaho-module.zip`](</Users/vhenss/Downloads/kyf42_full3814kaihatsu/35Garaho-work/out/modules-enhanced/KYF42-zhcn-V1-full-35garaho-module.zip>) | 19,411,826 | `4c88d432a8e8371b8f179266147bb30dce337a0c1915a8c9d816b53501a00ff0` |

- 基础：第 4 层完整模块（`f04025d13462398c4471dbf8b97516d1f92713aed55530bde7e3033ab813b2f3`，13,935,087 B）
- 新增：`system/product/app/35Garaho/35Garaho.apk`（SHA-256 `4b475f4a31409f1861f16264a8eb31cc92d7eaa6021a2e2d0821a8d4d25dbcc8`，原签名未改）
- 相对 L4 仅改：`module.prop`、`README.md`，并新增 35Garaho APK；其它文件逐字节一致。
- 模块 ID 与 L1–L4 相同（`kyf42_zhcn_v4`），**只能安装一个**；版本码 6 高于 L4 的 5。
- **⚠️ 本增强版不属于安全主模块**：内置第三方 35Garaho（`zes.grh`，ZESLauncher），它申请 INTERNET、定位、日历、悬浮窗、WRITE_SETTINGS、REQUEST_DELETE_PACKAGES、蓝牙/设备管理器等权限，代码含天气接口。L1–L4 主模块仍不含任何第三方 APK。不愿使用第三方应用请安装 L4。
- **未设默认桌面**：35Garaho 与原厂 AfpHome 共存，不自动启动、不预授权；按 Home 键或到默认应用设置里选择。
- **尚未在真机完整测试增强版**：离线校验通过；L4 的汉化/精简/APN 等沿用既有验证。是否安装请自行评估。
- **`＋メッセージ(SMS)` 名称不翻译**：这是短信应用（`com.kddi.android.cmail`），名称在 Manifest 写死为字面量 `＋メッセージ(SMS)`，不是字符串资源；RRO 无法覆盖，模块不改/不重签系统 APK。详见模块内 README 与 GitHub 仓库说明。
- 构建/校验报告：`report/validation-enhanced.md`；打包脚本：`scripts/build_enhanced_module.py`；校验脚本：`scripts/validate_enhanced_module.py`。

## 安装 / 切换

1. 已有 root + Magisk；先确认当前没有别的模块占用 `kyf42_zhcn_v4`（L1–L4 任一都会与本版互斥）。
2. Magisk App → 模块 → 从本地安装 → 选择 `KYF42-zhcn-V1-full-35garaho-module.zip` → 重启。
3. 重启后按 Home 键选择 35Garaho（或保持原厂 AfpHome）；需要时在系统设置中授予权限。
4. 要移除 35Garaho 但保留汉化/APN：改装 L4 `KYF42-zhcn-V1-full-module.zip`；完全移除：Magisk 卸载本模块后重启。

## 相关文件

- L4 基础包：`out/modules-v4/KYF42-zhcn-V1-full-module.zip`
- 仅 35Garaho 可选附加包（不含汉化/APN，独立 ID `kyf42_35garaho_optional`）：`out/extras/KYF42-35Garaho-optional-module.zip`
- 35Garaho 权限说明：`out/extras/README-35Garaho.md`
- 35Garaho 原 APK：`inputs/35Garaho.apk`
