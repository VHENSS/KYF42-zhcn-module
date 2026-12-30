#!/bin/sh
# KYF42 optional au apps re-enable
for p in \
  com.kddi.pass.launcher jp.kyocera.myau jp.auone.wallet com.kddi.market \
  com.kddi.android.chm jp.kyocera.corp.manager jp.kyocera.devicecontrol \
  com.kddi.android.checker_android com.kddi.android.email; do
  adb shell pm enable --user 0 "$p"
done
