#!/system/bin/sh
# KYF42 V1 Magisk module - uninstall cleanup.
# 恢复精简层停用的核心 au 包。Magisk 会在开机早期（框架尚未就绪）执行本脚本，
# 因此这里后台等待 boot_completed 后再调用 pm enable；若在系统运行时卸载则立即恢复。
REC=/data/adb/kyf42_debloat_disabled.txt
LOG=/data/adb/kyf42_v1.log

(
  i=0
  while [ "$(getprop sys.boot_completed)" != "1" ] && [ "$i" -lt 150 ]; do
    sleep 2
    i=$((i+1))
  done
  sleep 5
  [ -f "$REC" ] || exit 0
  tmp="$REC.tmp"
  : > "$tmp"
  while IFS= read -r pkg; do
    [ -n "$pkg" ] || continue
    n=0
    ok=0
    while [ "$n" -lt 8 ]; do
      out="$(pm enable --user 0 "$pkg" </dev/null 2>&1 | tr -d '\r')"
      if echo "$out" | grep -q 'new state: enabled'; then
        ok=1
        break
      fi
      case "$out" in
        *"Unknown package"*|*"not installed"*|*"does not exist"*) ok=1; break ;;
      esac
      sleep 2
      n=$((n+1))
    done
    if [ "$ok" = "1" ]; then
      echo "$(date) uninstall: restore $pkg: $out" >> "$LOG"
    else
      echo "$(date) uninstall: restore FAILED $pkg: $out" >> "$LOG"
      echo "$pkg" >> "$tmp"
    fi
  done < "$REC"
  if [ -s "$tmp" ]; then
    mv "$tmp" "$REC"
  else
    rm -f "$tmp" "$REC"
  fi
) >> "$LOG" 2>&1 &
exit 0
