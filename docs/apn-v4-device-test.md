# APN v4 实机验证记录（2026-12-30）

设备：KYF42，build `1.141PR.0140.a`（ro.boot.verifiedbootstate=orange，Magisk 31.1 root）。
SIM：早期测试为中国电信（46011），注册网络 SoftBank 44020（漫游/测试环境）；最终 V1 复测时为中国联通（46001）。

## 1. 现象与初查

- 模块文件确实已挂载：`/product/etc/apns-conf.xml` 为 20,595 B、90 条 `<apn>`、63 条 `mcc="460"`（与当时的 `out/modules-v4/apns-conf.xml` 逐字节相同，CRC32 `0x4b49de79`）。
- `/data/misc/apns/apns-conf.xml` 不存在（不存在更高优先级覆盖）。
- APN 设置查询日志：`ApnSettings: mccmnc = 46011`，`where = numeric="46011" AND NOT (type='ia' AND (apn="" OR apn IS NULL)) AND user_visible!=0 AND type <> "supl" AND type <> "mms"`，但界面显示 **无 APN**。
- 从设备备份 `telephony.db` 后查询：`carriers` 表共 **27 行**，全部是原厂 au/漫游 APN（numeric 44051/44052/44050/00101/44020/44010/42899/41401），没有 460 条目；`telephonyprovider.xml` 的 `apn_conf_checksum=1091055323`（旧值，mtime 2024-07-03）。即 **文件挂载正确，但旧 APN 数据库没有被刷新/重建**。

## 2. 手动修复验证

- 备份 `telephony.db`、`telephonyprovider.xml` 到 `/data/local/tmp/apn-backup-20261230-0510/`（副本在 `work/analysis/apn-v4/device-backup-20261230-0510/backup.tar`）。
- 停止 TelephonyProvider，删除 `databases/telephony.db*` 与 `shared_prefs/telephonyprovider.xml`（**未动 `mmssms.db`**），重启。
- 结果：
  - `telephony.db` 重建后 `carriers` 共 **90 行**；其中 `46011` 有 11 行，另有 46000/46001/…/46015 等；见 `work/analysis/apn-v4/device-test/telephony-after-manual-reset-90.db`。
  - `preferred-apn.xml` 选中 `apn_id1=78`；APN 列表直接显示 **APN_NAME_CTNET（已选中）** 与 **China Telecomm (IMS)**；见 `device-test/03-after-db-reset-ctnet-selected.png`。
  - `mmssms.db` 大小/mtime 未变（未触碰短信/彩信）。

## 3. 模块内固化：post-fs-data.sh

- 新增 `helpers/module-v4/post-fs-data.sh`，打包到两个模块根的 `post-fs-data.sh`：
  - 首次开机（`/data/adb/kyf42_apn_v4_applied` 不存在时）删除 `telephony.db*` 与 `telephonyprovider.xml`、`preferred-apn*.xml`；若存在 `/data/misc/apns/apns-conf.xml` 则改名备份；**绝不删除 `mmssms.db`**；成功后写标记与 `/data/adb/kyf42_apn_v4.log`。
  - 之后重启不再删除，保留用户自己编辑的 APN。
- 实机验证（新版 full 模块，2026-12-30 05:12 安装，Magisk CLI）：
  - 安装输出：`KYF42 中文 完整模块 / by VHENSS&大肥鱼`；`/data/adb/modules` 仅 `kyf42_zhcn_v4_full`（旧 base 与旧 full 已移除/升级）。
  - 重启后日志：`post-fs-data: APN DB first-boot reset (module /data/adb/modules/kyf42_zhcn_v4_full)`；`removed APN DB/prefs under /data/user_de/0/com.android.providers.telephony (mmssms.db untouched)`；`marker written`。
  - 重建后 `telephony.db`：**90 行**，46011 11 行（`device-test/telephony-after-module-auto-reset-90.db`）；`telephonyprovider.xml` 更新。
  - APN 列表再次显示 **APN_NAME_CTNET（已选中）** 与 **China Telecomm (IMS)**；见 `device-test/04-after-module-auto-reset-ctnet-selected.png`。
  - `mmssms.db` 未被删除/修改。

## 4. 结论

- 模块的 APN 文件内容与挂载路径没有问题；问题是旧 `telephony.db` 未随模块文件更新。
- 新版模块（含 `post-fs-data.sh`）在 APN 文件哈希变化时自动清一次旧 APN 数据库，实测 APN 立即出现并自动选中；无需手动添加 APN。
- 注意：APN 只负责数据接入点；本机在测试环境为 SoftBank 漫游，实际国内 VoLTE/频段/彩信能力仍需回国实卡验证；广电 46015、46005/46006 派生条目等风险见 `report/apn-integration-v4.md`。
- 建议只安装一个模块（base 或 full）；本次设备保留了新版 full，移除了旧 base。

## 5. 证据文件

- `work/analysis/apn-v4/device-test/01-before-no-apn.png`（无 APN）
- `work/analysis/apn-v4/device-test/02-before-numeric-46011-no-apn.png`（mccmnc=46011 时仍无 APN）
- `work/analysis/apn-v4/device-test/03-after-db-reset-ctnet-selected.png`（手动清库后）
- `work/analysis/apn-v4/device-test/04-after-module-auto-reset-ctnet-selected.png`（新版模块自动清库后）
- `work/analysis/apn-v4/device-test/05-v1-after-install-china-unicom.png`（最终 V1 full 首次重启后，中国联通 APN 列表）
- `work/analysis/apn-v4/device-test/06-v1-after-second-boot-china-unicom.png`（第二次重启后，APN 列表与选中项保持）
- `work/analysis/apn-v4/device-test/07-v1-telecom-swap-ctnet-selected.png`（换回中国电信卡后，CTNET 已选中）
- `work/analysis/apn-v4/device-test/telephony-before-27-au.db` / `telephony-after-manual-reset-90.db` / `telephony-after-module-auto-reset-90.db`
- `work/analysis/apn-v4/device-backup-20261230-0510/backup.tar`（修复前备份）

## 6. 最终 V1（112 条 APN + 哈希标记）实机复测记录（2026-12-30，已验证）

- 05:04–05:13：旧版自动清理脚本（固定标记 `/data/adb/kyf42_apn_v4_applied`）在 KYF42 上验证：旧 `telephony.db` 27 条 → 清库/重启 → 90 条；中国电信 46011 APN 列表自动出现 `APN_NAME_CTNET`（选中）与 `China Telecomm (IMS)`；`mmssms.db` 未动。确认“清旧 APN 数据库”本身有效。
- 随后追加 22 条 APN（合并文件 112 条，SHA-256 `fa38f77c…b0b3`），`post-fs-data.sh` 改为**哈希标记**（`/data/adb/kyf42_apn_v4_sha256`），相同 APN 文件再次开机不清；加入 `customize.sh` 确保 Magisk 安装后 `post-fs-data.sh` 为 0755（Magisk 默认把根目录文件设为 0644，脚本不会执行）。
- 05:25–05:27：发现旧稿的 `grep '46015'` 就绪检查永远匹配不到（APN 文件写成 `mcc="460" mnc="15"` 分开字段），导致 `47f08802`/`571702bc` 那版首次未触发清库；改为 `grep -q 'cbnet'` + `grep -q 'rakuten.jp'` 后重新打包最终 V1：base `685f8e2f…63cd`、full `bf7763f4…da27`，校验 108/108 PASS。
- 05:34–05:37：把最终 V1 full 刷入手机（Magisk 31.1），首次重启验证：
  - 模块 `module.prop`：`version=V1`、`versionCode=4`、`author=VHENSS&大肥鱼`；`post-fs-data.sh` 为 0755，与最终 zip 内脚本逐字节一致（SHA-256 `c91d0e68…0ae7`）。
  - 日志：`post-fs-data: APN DB reset because APN file changed`，`apn_source=/data/adb/modules/kyf42_zhcn_v4_full/system/product/etc/apns-conf.xml`，`current_apn_sha256=fa38f77c…b0b3`，`marker written: /data/adb/kyf42_apn_v4_sha256 (fa38f77c…)`；`mmssms.db` 未动（mtime 保持 05:35，大小 126,976）。
  - `/product/etc/apns-conf.xml` = 112 条，SHA-256 `fa38f77c…b0b3`；`telephony.db` = **112 条**：44010=3、44011=1、44020=5、44051=9、45403=3、45404=2、45431=1、45502=3、45507=3、46011=11、46015=4。
  - 当前为中国联通 46001 SIM：APN 列表显示 `APN_NAME_CUNET`（已选中）、`APN_NAME_CUMMS`、`China Union (IMS)`，截图 `05-v1-after-install-china-unicom.png`。
- 05:39：第二次重启验证：日志新增 `post-fs-data: APN unchanged (fa38f77c…); skip reset`；marker 仍为 `fa38f77c…`；`telephony.db` 仍 112 条；`/product/etc/apns-conf.xml` 仍 112 条；APN 列表仍为上述联通条目，截图 `06-v1-after-second-boot-china-unicom.png`。确认**不会每次开机清理**。
- 手机当前仅安装 `kyf42_zhcn_v4_full`（V1 full），未安装 base；旧 `/data/adb/kyf42_apn_v4_applied` 遗留文件保留但已不再使用。
- 05:42–05:43：热插拔换回中国电信卡复测（未重装模块、未清库）：
  - 手机重启后 SIM 识别为 `46011 中国电信`；`/data/adb/modules` 仍仅 `kyf42_zhcn_v4_full`（V1）；日志新增 `post-fs-data: APN unchanged (fa38f77c…); skip reset`（换卡后未重复清库）；`telephony.db` 仍 112 条，其中 46011=11（_id 76–86，含 `APN_NAME_CTNET`、`China Telecomm (IMS)`、`APN_NAME_CTMMS`、`APN_NAME_CTWAP`）。
  - 换卡后新 SIM 的 subId 变为 **2**（原联通为 1）。用旧 sub_id=1 打开的 APN 设置页会缓存旧订阅，显示“无 APN”（查询条件 `numeric=""`）；这是 APN 设置页的旧实例问题，不是数据库丢失。按 Back 退出旧页面后，以 `--ei sub_id 2` 重新打开，APN 列表正常显示 **`APN_NAME_CTNET`（已选中）** 与 **`China Telecomm (IMS)`**，截图 `07-v1-telecom-swap-ctnet-selected.png`。
  - 数据漫游开关保持关闭（`data_roaming=0`，当前网络 SoftBank 44020 为漫游）；因此移动数据不会拨号，系统提示“数据网络漫游已停用”。APN 列表/选择已验证正常，实际数据连通需在允许漫游时才能测；当前未开启漫游。

## 7. 强化 APN 库（821 条）与最终 V1 复测（2026-12-30）

- 最终 APN 文件：`out/modules-v4/apns-conf.xml`，821 条定义、170,837 B、SHA-256 `710b7e54982ac61025775159d95e3f479e0fbabcf0827099c2a32ca1ac005cb4`；覆盖 11 个 MCC（中国大陆 460、中国香港特别行政区 454、中国澳门特别行政区 455、中国台湾地区 466、日本 440/441、韩国 450、越南 452、新加坡 525、马来西亚 502、泰国 520）。详见 `report/apn-v4-expansion.md`。
- 安装最终 L4 后首次重启：`post-fs-data.sh` 检测 APN 哈希由 `fa38f77c…` 变为 `710b7e54…`，自动重置旧 APN 库并写标记；`/product/etc/apns-conf.xml` = 821 条定义，`telephony.db` = **801 行**（Android TelephonyProvider 唯一约束去重 20 条重复定义；所有 XML 条目的 numeric+apn+type 均可在库中找到）。`mmssms.db` 未动。
- 中国电信 46011（当前 SIM）：数据库 46011 = 20 行；APN 设置页（从 Settings 传入当前 sub_id）`mccmnc = 46011`，显示 `APN_NAME_CTNET` 已选中、ctlte、中国电信 GPRS/NET、`China Telecomm (IMS)`、IMS 等；截图 `09-reinstall-821-apn-ctnet.png`、`10-final-no-garaho-apn-ctnet.png`。
- 第二次重启：日志 `APN unchanged (710b7e54…); skip reset`，数据库保持 801 行，确认不会每次开机重建。
- **移除模块 → 重置 APN → 重装**实机验证：
  1. 在模块目录创建 `remove` 标记后重启：模块被 Magisk 移除；`uninstall.sh` 恢复全部 10 个停用 au 包（`pm list packages -d` = 0），记录文件清理；`/product/etc/apns-conf.xml` 回到原厂 27 条（SHA-256 `273c8238…`），DB 仍为旧 801 行。
  2. 清除运行时 `telephony.db*`、`telephonyprovider.xml`、`preferred-apn*.xml` 及 APN 标记（不动 `mmssms.db`）并重启：模块不在，系统按原厂 27 条重建 `telephony.db` = **27 行**；短信库 mtime 未变。
  3. 重新安装最终 L4 并重启：`post-fs-data.sh` 看到 `previous=none`，自动清库重建并写标记 `710b7e54…`；`telephony.db` 恢复为 **801 行**，46011 = 20 行；APN 页 `APN_NAME_CTNET` 再次出现；精简层重新停用 10 个包。验证了“重置 APN 后重装模块 APN 正常恢复”。
- **安全文件夹闪退修复**：日志显示 `org.kyf42.safetyfolder/.SafetyFolderActivity` 抛 `NoClassDefFoundError: SafetyFolderActivity$Entry`（`build_safety_folder.py` 只把外层 class 交给 D8，漏掉内部类）；已改为打包全部 class，并加入内部类校验。重装后 `am start -n org.kyf42.safetyfolder/.SafetyFolderActivity` 正常显示「灾害预警」「数据备份与恢复」，无 FATAL/崩溃对话框；截图 `08-safety-folder-fixed.png`。
- **取消 SIM/APN 页面监听**：最终 `service.sh` 只保留精简停用/恢复逻辑，处理完退出；确认安装后无 `kyf42_zhcn_v4/service.sh` 常驻进程、无 `logcat -s ApnSettings` 进程；APN 选择完全由 Android TelephonyProvider 原生按 MCC/MNC 匹配。
- **35Garaho 移出主模块**：最终 L4 不再包含 `35Garaho.apk`；保留原厂 AfpHome 桌面；35Garaho 单独放在 `out/extras/KYF42-35Garaho-optional-module.zip`（申请 INTERNET/定位/日历等，不属于主模块安全声明）。手机上原有 `zes.grh` 是系统既有用户应用（firstInstallTime 2024-07-03），不是本次主模块安装的。
- 最终校验：`report/validation-v4.md` **223/223 PASS**；`report/security-audit-v1.md` **147/147 PASS**。最终 L4 `KYF42-zhcn-V1-full-module.zip` 13,935,087 B、SHA-256 `f04025d13462398c4471dbf8b97516d1f92713aed55530bde7e3033ab813b2f3`。
