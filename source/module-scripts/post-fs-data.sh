#!/system/bin/sh
# KYF42 v4 Magisk module - APN database reset ONLY when the mounted APN file
# changes (first install or module update), not on every boot.
#
# Why: the module mounts a merged /product/etc/apns-conf.xml, but a telephony.db
# created before the module was installed can keep the old 27 au APNs and
# TelephonyProvider will then show "无 APN" for Chinese SIMs.  When the APN file
# hash differs from the last applied hash, remove ONLY the APN database/prefs
# so TelephonyProvider recreates them from the merged file.  mmssms.db (SMS/MMS)
# is NOT touched.  Same APN file on later boots => no deletion.

# Magisk may run this before the /product magic mount is visible; read the APN
# file directly from the module directory (same bytes as the mounted file).
# Do not rely on $0/MODDIR format; search the known module paths explicitly.
APN=""
for M in /data/adb/modules/kyf42_zhcn_v4 \
         /data/adb/modules/kyf42_zhcn_v4_full /data/adb/modules/kyf42_zhcn_v4_base \
         /data/adb/modules_update/kyf42_zhcn_v4 \
         /data/adb/modules_update/kyf42_zhcn_v4_full /data/adb/modules_update/kyf42_zhcn_v4_base; do
  if [ -f "$M/system/product/etc/apns-conf.xml" ]; then
    APN="$M/system/product/etc/apns-conf.xml"
    break
  fi
done
[ -n "$APN" ] || APN=/product/etc/apns-conf.xml
MARKER=/data/adb/kyf42_apn_v4_sha256
LOG=/data/adb/kyf42_apn_v4.log
MODDIR=${0%/*}

CUR=$(sha256sum "$APN" 2>/dev/null | awk '{print $1}')
if [ -z "$CUR" ] || ! grep -q 'cbnet' "$APN" 2>/dev/null || ! grep -q 'rakuten.jp' "$APN" 2>/dev/null; then
  echo "$(date) post-fs-data: APN file not ready/merged (apn=$APN cur=${CUR:-none}); skip" >> "$LOG"
  exit 0
fi
if [ -f "$MARKER" ] && [ "$(cat "$MARKER" 2>/dev/null)" = "$CUR" ]; then
  echo "$(date) post-fs-data: APN unchanged ($CUR); skip reset" >> "$LOG"
  exit 0
fi

{
  echo "=== $(date) post-fs-data: APN DB reset because APN file changed (module $MODDIR) ==="
  echo "apn_source=$APN"
  echo "current_apn_sha256=$CUR previous=$(cat "$MARKER" 2>/dev/null || echo none)"
  # A stray /data/misc/apns/apns-conf.xml has higher priority than product.
  if [ -f /data/misc/apns/apns-conf.xml ]; then
    BAK="/data/misc/apns/apns-conf.xml.bak-kyf42-$(date +%Y%m%d%H%M%S)"
    mv /data/misc/apns/apns-conf.xml "$BAK" && echo "moved data apns override -> $BAK"
  fi

  FOUND=0
  for D in /data/user_de/0/com.android.providers.telephony /data/user/0/com.android.providers.telephony; do
    if [ -d "$D/databases" ]; then
      FOUND=1
      ls -l "$D/databases/telephony.db"* 2>/dev/null
      rm -f "$D/databases/telephony.db" \
            "$D/databases/telephony.db-wal" \
            "$D/databases/telephony.db-shm" \
            "$D/databases/telephony.db-journal"
      rm -f "$D/shared_prefs/telephonyprovider.xml" \
            "$D/shared_prefs/preferred-apn.xml" \
            "$D/shared_prefs/preferred-full-apn.xml"
      echo "removed APN DB/prefs under $D (mmssms.db untouched)"
    fi
  done

  if [ "$FOUND" = "1" ]; then
    echo "$CUR" > "$MARKER"
    echo "marker written: $MARKER ($CUR)"
  else
    echo "telephony databases dir not found; will retry next boot"
  fi
} >> "$LOG" 2>&1
exit 0
