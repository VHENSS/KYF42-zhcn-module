# CHANGELOG

## V1（versionCode 5，2026-12-30）

### 四层模块
- 拆分为 L1 仅汉化 / L2 汉化+精简 / L3 汉化+精简+APN / L4 汉化+精简+APN+壁纸+开机动画（保留原厂桌面）。
- 四层共用模块 ID `kyf42_zhcn_v4`，只能安装一个，切换层直接覆盖。

### 强化 APN 库
- 112 条扩展到 **821 条定义**，覆盖 11 个 MCC：中国大陆、中国香港特别行政区、中国澳门特别行政区、中国台湾地区（两岸三地），以及日本、韩国、越南、新加坡、马来西亚、泰国。
- 来源：AOSP main、LineageOS 22.1、AOSP 10/15、device/sample；补齐同运营商别名 MNC（au/SoftBank/KT/SKT/CSL/SmarTone/T Star/SingTel/StarHub/M1/Celcom/NT Mobile 等）；官方资料补充 Y!mobile v6、Soracom、Circles.Life、Tune Talk、HKBN。
- APN 选择完全交给 Android 原生 TelephonyProvider；模块只写 APN 源文件，并在 APN 文件哈希变化时重建一次旧库（不碰 `mmssms.db`）。实机导入 801 行（SQLite 唯一约束去重 20 条重复定义）。
- 取消 SIM/APN 页面监听与后台轮询：`service.sh` 只负责精简停用/恢复，处理完退出。

### 精简层
- 核心 10 个 au 包自动 `pm disable-user`、记录、可恢复；卸载/切 L1/`kyf42_debloat_off` 恢复。
- 修复恢复脚本：`pm` 调用增加 `</dev/null`，避免 SELinux 拒绝读记录文件；增加 PackageManager 就绪等待与失败重试，失败项保留到记录文件。
- 可选组 9 包改为简单 adb 批处理/Shell 脚本；不再打包跨平台工具包。

### 修复
- 安全文件夹闪退：D8 只打包外层 Activity 导致缺 `SafetyFolderActivity$Entry`/`$FolderAdapter`/`$1`；改为打包全部 class 并加入构建/校验检查。
- 换卡/旧 APN 页面显示问题：不再由模块自动修正；从系统设置重新进入 APN 页面即可，数据 APN 由原生逻辑选择。

### 安全与发布
- 主模块移除 35Garaho 第三方桌面（保留原厂 AfpHome）；35Garaho 仅作本地可选附加包，不进本仓库。
- 安全审计 147/147 PASS；离线校验 223/223 PASS。
- 实机验证：CTNET/CUNET 自动选中；移除模块→重置 APN→原厂 27 条→重装模块→重建 801 条；精简恢复；安全文件夹正常。
