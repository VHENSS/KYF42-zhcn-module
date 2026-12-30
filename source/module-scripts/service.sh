#!/system/bin/sh
# KYF42 V1 Magisk module - service helper (all tiers use this script).
#
# 只处理“精简层”的 au 包停用/恢复；不参与 APN 选择，不监听 SIM，不读 logcat，
# 不读取短信/通话/联系人/手机号/IMSI/ICCID，不联网、不上传。
#
# APN 选择完全交给 Android 原生 TelephonyProvider：它按 SIM 的 MCC/MNC 在
# /product/etc/apns-conf.xml 中匹配。模块只写 APN 源文件；首次安装或 APN 文件
# 哈希变化时，由 post-fs-data.sh 清理一次旧 APN 数据库，让系统重新导入。
# 本脚本不含任何 APN/UI 监听逻辑，也不常驻后台（做完精简处理后退出）。
#
# 精简层（模块内带 debloat.list 时）：开机后停用核心 au 包，并把实际停用的包
# 记录到 /data/adb/kyf42_debloat_disabled.txt；卸载模块或切回不含精简层的版本
# 时自动恢复。创建 /data/adb/kyf42_debloat_off 可跳过停用并恢复已停用包。

LOG=/data/adb/kyf42_v1.log
DEBLOAT_RECORD=/data/adb/kyf42_debloat_disabled.txt
DEBLOAT_OFF=/data/adb/kyf42_debloat_off

log() { echo "$(date) service: $*" >> "$LOG"; }

MODDIR=""
for M in /data/adb/modules/kyf42_zhcn_v4 \
         /data/adb/modules/kyf42_zhcn_v4_full \
         /data/adb/modules/kyf42_zhcn_v4_base \
         /data/adb/modules_update/kyf42_zhcn_v4 \
         /data/adb/modules_update/kyf42_zhcn_v4_full \
         /data/adb/modules_update/kyf42_zhcn_v4_base; do
  if [ -f "$M/module.prop" ]; then MODDIR="$M"; break; fi
done

# Wait for boot so pm/dpm are ready. PackageManager can still reject binder calls
# for a few seconds after boot_completed; settle and retry below.
i=0
while [ "$(getprop sys.boot_completed)" != "1" ] && [ "$i" -lt 150 ]; do
  sleep 2
  i=$((i+1))
done
sleep 5

enable_pkg() {
  pkg="$1"
  n=0
  while [ "$n" -lt 8 ]; do
    out="$(pm enable --user 0 "$pkg" </dev/null 2>&1 | tr -d '\r')"
    if echo "$out" | grep -q 'new state: enabled'; then
      log "debloat restore $pkg: $out"
      return 0
    fi
    case "$out" in
      *"Unknown package"*|*"not installed"*|*"does not exist"*)
        log "debloat restore $pkg: not installed"
        return 0 ;;
    esac
    sleep 2
    n=$((n+1))
  done
  log "debloat restore FAILED $pkg: $(printf '%s' "$out" | tail -n1)"
  return 1
}

disable_pkg() {
  pkg="$1"
  n=0
  while [ "$n" -lt 5 ]; do
    out="$(pm disable-user --user 0 "$pkg" </dev/null 2>&1 | tr -d '\r')"
    if echo "$out" | grep -q 'new state: disabled-user'; then
      echo "$out"
      return 0
    fi
    case "$out" in
      *"Unknown package"*|*"not installed"*|*"does not exist"*) return 0 ;;
    esac
    sleep 2
    n=$((n+1))
  done
  echo "$out"
  return 1
}

restore_debloat() {
  [ -f "$DEBLOAT_RECORD" ] || return 0
  tmp="$DEBLOAT_RECORD.tmp"
  : > "$tmp"
  while IFS= read -r pkg; do
    [ -n "$pkg" ] || continue
    enable_pkg "$pkg" || echo "$pkg" >> "$tmp"
  done < "$DEBLOAT_RECORD"
  if [ -s "$tmp" ]; then
    mv "$tmp" "$DEBLOAT_RECORD"
  else
    rm -f "$tmp" "$DEBLOAT_RECORD"
  fi
}

run_debloat() {
  if [ -z "$MODDIR" ] || [ ! -f "$MODDIR/debloat.list" ]; then
    # 仅汉化 / 汉化+精简+APN 等不含精简层的版本：恢复之前精简层停用的包。
    restore_debloat
    return 0
  fi
  if [ -f "$DEBLOAT_OFF" ]; then
    restore_debloat
    log "debloat skipped (opt-out flag $DEBLOAT_OFF)"
    return 0
  fi
  # DeviceAdmin 组件先取消激活（root 下 best effort）。
  for comp in \
    com.kddi.selfcare.client/com.kddi.selfcare.client.DeviceAdmin \
    com.kddi.afp.safetyaccess/com.kddi.afp.safetyaccess.FSDeviceAdminReceiver; do
    dpm remove-active-admin --user 0 "$comp" </dev/null >/dev/null 2>&1
  done
  while IFS= read -r pkg; do
    pkg="$(printf '%s' "$pkg" | tr -d ' \r')"
    [ -n "$pkg" ] || continue
    case "$pkg" in \#*) continue ;; esac
    if pm list packages -e "$pkg" </dev/null 2>/dev/null | grep -q "package:$pkg"; then
      sleep 0.3
      if out="$(disable_pkg "$pkg")"; then
        grep -qxF "$pkg" "$DEBLOAT_RECORD" 2>/dev/null || echo "$pkg" >> "$DEBLOAT_RECORD"
        log "debloat disabled $pkg: $out"
      else
        log "debloat FAILED $pkg: $(printf '%s' "$out" | tail -n1)"
      fi
    fi
  done < "$MODDIR/debloat.list"
}

run_debloat
exit 0
