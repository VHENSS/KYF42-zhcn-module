# source/ 说明

这里放主模块相关的可审计源码与工具，方便复现校验；不包含任何系统镜像、root 镜像或固件。

- `module-scripts/`：模块根脚本（post-fs-data.sh、service.sh、uninstall.sh、customize.sh、debloat.list）。
- `helpers/safety-folder/`、`helpers/locale-picker/`：两个自建 helper 的源码、资源与 Manifest（仅这两个 helper 含代码；其余 RRO 纯资源）。
- `tools/audit_module_v1.py`：主模块安全/隐私静态审计（147 项）；`validate_modules_v4.py`：离线校验（223 项）；`build_safety_folder.py`：安全文件夹 helper 构建脚本（含内部类打包检查）；`build_locale_picker_v4.py`：语言选择器 helper 构建脚本。
- `apn/augment_apn_v4c.py`：强化 APN 库生成器；`apns-conf.v4-base112.xml` 为 112 条基础前缀；`extra-carriers-v4b.json` 为早期追加清单；`apn-expansion-v4c.json` 为最终覆盖/来源/缺口报告。

注意：这些脚本中 `WORK` 等路径按原构建机写死（`/Users/vhenss/Downloads/...`）；在别的机器复现时请把 `WORK`/路径改为你的工作目录。`audit_module_v1.py` 的检查逻辑与阈值本身不依赖联网。
