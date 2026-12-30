KYF42 可选 au 应用停用/恢复脚本（纯 adb，不再打包工具包）
============================================================

模块的“精简层”（L2/L3/L4）已自动停用核心 10 个 au 包，并在卸载/切回 L1 时自动恢复，
因此这里只列“可选组”9 个包（au Market、SmartPass、My au、au PAY、邮件等）：

  com.kddi.pass.launcher
  jp.kyocera.myau
  jp.auone.wallet
  com.kddi.market
  com.kddi.android.chm
  jp.kyocera.corp.manager
  jp.kyocera.devicecontrol
  com.kddi.android.checker_android
  com.kddi.android.email

Windows：双击 disable-au-optional.bat / enable-au-optional.bat
macOS/Linux：sh disable-au-optional.sh / sh enable-au-optional.sh
前提：电脑已装 adb 并在 PATH 中，手机已开启 USB 调试并授权。

注意：Mamoru 的 SmartPass 存取/云端/应用备份可能依赖 au Market、SmartPass、au ID；
禁用可选组后这些功能可能不可用。模块本身不会停用这些可选包。

如果只是想让模块的精简层不自动停用核心 10 包：
  创建 /data/adb/kyf42_debloat_off 后重启（会恢复已停用包），
  或改装 L1“仅汉化”/卸载模块（uninstall.sh 自动恢复）。
