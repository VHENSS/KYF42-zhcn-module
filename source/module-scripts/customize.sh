#!/system/bin/sh
# Magisk module installer sets root-level files to 0644 by default.
# Keep module scripts executable so Magisk runs post-fs-data.sh/service.sh,
# and uninstall.sh can run its cleanup.
for f in post-fs-data.sh service.sh uninstall.sh; do
  [ -f "$MODPATH/$f" ] && set_perm "$MODPATH/$f" 0 0 0755
done
