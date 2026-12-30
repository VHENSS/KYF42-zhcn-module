@echo off
rem KYF42 optional au apps disable (core 10 are handled by the module's 精简层)
rem Requires adb in PATH and USB debugging authorized. Reversible with enable-au-optional.bat
where adb >nul 2>nul || (echo adb not found in PATH & exit /b 1)
for %%P in (
  com.kddi.pass.launcher
  jp.kyocera.myau
  jp.auone.wallet
  com.kddi.market
  com.kddi.android.chm
  jp.kyocera.corp.manager
  jp.kyocera.devicecontrol
  com.kddi.android.checker_android
  com.kddi.android.email
) do adb shell pm disable-user --user 0 %%P
echo Done. Re-enable with enable-au-optional.bat
pause
