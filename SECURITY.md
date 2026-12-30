# 安全与隐私声明

## 范围

本声明适用于 `modules/` 下四个**主模块**（L1–L4）。可选的 35Garaho 第三方桌面（含独立 Release `v1-enhanced` 的“完整增强版”）、adb 批处理脚本、原厂衍生素材不在此“绝对安全/不联网”声明范围内，详见 `NOTICE.md`。

## 主模块承诺（并已通过静态审计验证）

- 不联网：脚本无网络命令/URL；APK 无 `INTERNET` 权限；无原生库/无 Zygisk/LSPosed。
- 不收集/不上传：无遥测、无统计、无账号、无云端；不向任何服务器发送数据。
- 不读取用户信息：不读短信、通话、联系人、手机号、IMSI、ICCID、定位、日历、相机、麦克风、存储；不读 logcat，不读 SIM 运营商代码。
- 不格机/不破坏数据：无 `pm clear`、无 `rm -rf`、无 `dd`、无 `fastboot`、无格式化；APN 重建只删 `telephony.db*` 与 APN 偏好，保留 `mmssms.db` 短信库。
- 精简层只做可逆的 `pm disable-user`/`pm enable` 并记录；卸载/切回 L1/`kyf42_debloat_off` 可恢复。
- 只写入系统相关内容：通过 Magisk 挂载 `/product` 模块文件；不改/不重签系统 APK、不改 boot/vbmeta。

审计结果：**147/147 PASS**，见 `SECURITY-AUDIT.md` 与可复现脚本 `source/tools/audit_module_v1.py`。

## 已知边界

- 静态审计不是数学意义上“绝无漏洞”的证明；主模块代码量小、无第三方 App、无原生库，覆盖范围完整可复现。
- 翻译/壁纸/动画等原厂衍生素材的版权归原权利人，公开再分发前需自行确认许可。
- Android 系统更新后，新增/改名的资源、APN 路径或组件可能让部分功能失效；模块不会修改系统 APK，最坏是部分翻译/入口/APN 失效。

## 报告问题

请在 GitHub Issues / Security Advisory 中描述：模块层级、固件版本、复现步骤、相关日志（请自行删除个人信息）。不要在公开 issue 中上传个人数据或未公开漏洞利用细节。
