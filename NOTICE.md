# NOTICE / 版权与第三方声明

KYF42 中文 V1 四层 Magisk 模块是非官方个人项目，与 KYOCERA Corporation、au（KDDI）、京瓷及其他原厂应用权利人无关联，也未获其背书。

## 原厂资源与素材

- 翻译 RRO 是对用户自有设备中已安装应用资源的简体/繁体中文覆盖；资源名称、原始字符串、界面布局、图标等版权归原厂/原权利人。
- 壁纸 RRO、开机/关机动画来自用户提供的素材或对用户自有设备原厂素材的修改；版权/许可归原权利人。
- 本仓库不包含原厂 APK、系统镜像、root 镜像、固件或 EDL 备份；也不对这些素材主张版权。
- 这些素材仅供个人学习、备份、互操作与已购设备上的个人使用；公开再分发（包括在 GitHub Release 中提供包含原厂衍生素材的 zip）前，请自行确认当地法律、权利人许可与商标使用规则。

## APN 数据

- APN 来源包括 AOSP `device/sample`（Apache License 2.0）、LineageOS `vendor_lineage` 的 `apns-conf.xml`（按其开源许可使用/参考）、公开 MCC-MNC 列表、各运营商公开 APN 说明（Y!mobile、Soracom、Circles.Life、Tune Talk、HKBN 等）。
- APN 列表中的 `user`/`password` 是运营商公开接入点参数，不是用户个人凭据；本仓库不包含任何用户 SIM/账号/位置/通信数据。
- APN 仅解决数据接入点；不保证所有运营商在所有频段/VoLTE/IMS/5G 下可用。

## 第三方应用（主模块未包含；增强版 Release 按需附带）

- **35Garaho（ZESLauncher）** 是第三方应用，包名 `zes.grh`，签名显示 `CN=ZESLauncher, OU=OpenSource, O=ZESLauncher, C=CN`，代码内含 Apache 2.0 等开源声明；其代码、资源、商标与许可归原作者/权利人所有。主模块 L1–L4 已移出它，`main` 分支不存放该 APK。独立 Release [`v1-enhanced`](https://github.com/VHENSS/KYF42-zhcn-module/releases/tag/v1-enhanced) 提供“L4 + 原样内置 35Garaho APK”的完整增强版，供明确知情的用户选用；APK 未修改、未重签，其权限/联网行为/许可由 35Garaho 自身决定，本项目不为其背书，也不对其行为负责。
- 再分发或商用 35Garaho 前，请自行核对原作者仓库的许可证与署名要求；如权利人提出异议，将停止在 Release 中附带并从后续版本移除。
- AOSP、LineageOS 等名称仅用于说明数据来源与致谢，不表示其对本项目背书。

## 许可范围

- `LICENSE` 中的 MIT 许可仅适用于本项目作者原创的脚本、构建/校验/审计工具与 helper 应用源码/文档。
- 原厂衍生资源（翻译覆盖、壁纸、动画等）不在 MIT 许可范围内，版权归原权利人。
- 本项目按“现状”提供，不附带任何明示或默示担保；使用风险自负。
