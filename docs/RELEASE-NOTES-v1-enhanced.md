# KYF42 中文 V1 完整增强版（内置 35Garaho）

> 这是**可选的第三方合集增强版**，不是 L1–L4“安全主模块”。内置的 35Garaho 是第三方应用，申请联网/定位/日历等权限；不想使用第三方应用请下载主模块 L4。

## 文件

| 文件 | 大小 | SHA-256 |
|---|---:|---|
| `KYF42-zhcn-V1-full-35garaho-module.zip` | 19,411,826 B | `59ecbed99aac92cba36689e48ac90d13abb669c2406b6cb232dd69e0adb2ae6c` |

Release 同时提供 `README-enhanced.md`、`validation-enhanced.md`、`SHA256SUMS`。下载后请核对 SHA-256：

```bash
shasum -a 256 -c SHA256SUMS
```

## 这是什么

- **基础 = L4 完整模块**（`f04025d1…`）：105 个四地区翻译 RRO、六语言选择器、au 精简、821 条强化 APN、壁纸、开机/关机动画，保留原厂 AfpHome。
- **新增 = 35Garaho**（`zes.grh` 0.1.0，versionCode 1，原签名 `CN=ZESLauncher…`，APK SHA-256 `4b475f4a…`）：原样放入 `system/product/app/35Garaho/35Garaho.apk`，未修改、未重签。
- 相对 L4 仅改 `module.prop`、`README.md`，并新增 35Garaho APK；其余 120 个文件逐字节一致（离线校验 **114/114 PASS**）。
- 模块 ID 仍为 `kyf42_zhcn_v4`，`version=V1-35Garaho`、`versionCode=6`；与 L1–L4 互斥，安装即替换 L4；改装 L4 即移除 35Garaho。

## 安装（由你在手机上自行操作）

1. 确认手机已解锁、已 root、Magisk 可用；当前若装了 L1–L4 任一模块，直接覆盖即可（同一 ID）。
2. 把 `KYF42-zhcn-V1-full-35garaho-module.zip` 传到手机。
3. Magisk App → 模块 → 从本地安装 → 选择该 zip → 重启。
4. 重启后原厂 AfpHome 仍是默认桌面；按 Home 键选择 35Garaho，或到 设置 → 应用 → 默认应用 → 主屏幕应用 选择。
5. 35Garaho 的运行时权限由系统弹窗控制，请按需授予或拒绝；模块不会预授权、不自动启动、不设默认桌面。

## ⚠️ 第三方权限与风险

35Garaho 在 Manifest 中申请：

- `INTERNET`
- `ACCESS_COARSE_LOCATION`
- `READ_CALENDAR`
- `SYSTEM_ALERT_WINDOW`
- `WRITE_SETTINGS`
- `REQUEST_DELETE_PACKAGES`
- `SET_WALLPAPER`、`EXPAND_STATUS_BAR`、`ACCESS_NOTIFICATION_POLICY`、`MODIFY_AUDIO_SETTINGS`、`SET_ALARM`
- `BLUETOOTH` / `BLUETOOTH_ADMIN` / `BLUETOOTH_CONNECT`
- `ACCESS_WIFI_STATE` / `CHANGE_WIFI_STATE`

代码内含天气等网络接口（open-meteo、openweathermap、seniverse、JMA）。这些行为由 35Garaho 自身决定，**不属于** L1–L4 的“不联网、不读隐私”安全声明。是否安装、是否授权请自行判断；不想要它时改装 L4 或卸载模块即可。

## 未做的事 / 已知边界

- **未设默认桌面、未预授权、未自动启动**；原厂 AfpHome 保留。
- **尚未在真机完整测试**（2039/3814 均未安装此增强版）；只做了离线逐字节/权限/脚本校验。L4 的汉化/精简/APN 等沿用既有验证。
- **不修改/不重签系统 APK**；`＋メッセージ(SMS)`（短信应用 `com.kddi.android.cmail`）名称在 Manifest 写死为字面量，RRO 无法覆盖，故仍显示日文；详见 README 与安装教程。
- 35Garaho targetSdk 35，在 Android 10 基座上可能有兼容差异。

## 相关链接

- 主仓库：<https://github.com/VHENSS/KYF42-zhcn-module>
- 主模块 L1–L4 Release：<https://github.com/VHENSS/KYF42-zhcn-module/releases/tag/v1>
- 35Garaho 来自用户提供的 `inputs/35Garaho.apk`（ZESLauncher 第三方开源应用）；权利与许可归原作者，详见仓库 `NOTICE.md`。
