#!/bin/sh
# PID 1 of a sandbox with `--engine`, inside the microVM. It starts as root only to mount the engine's disk, then runs the kit's command as the
# agent's user: root here is root of the microVM's own kernel, not of the host.
set -eu
disk=/engine/disk.img
dir=/var/lib/engine
if [ ! -f "$disk" ]; then
    truncate -s "${QH_ENGINE_GB:-20}G" "$disk.new"
    mkfs.ext4 -q -F -m 0 "$disk.new"
    mv "$disk.new" "$disk"
fi
e2fsck -p "$disk" >/dev/null 2>&1 || true
mount -o loop,noatime "$disk" "$dir"
mkdir -p "$dir/storage" "$dir/tmp" /tmp/run
chown "$QH_UID:$QH_UID" "$dir" "$dir/storage" "$dir/tmp" /tmp/run
chmod 700 /tmp/run
exec setpriv --reuid="$QH_UID" --regid="$QH_UID" --init-groups "$@"
