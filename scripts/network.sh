#!/bin/bash
# Network monitor: samples RX/TX byte counters from /proc/net/dev.

interface=$(ip route 2>/dev/null | awk '/default/ {print $5; exit}')
if [ -z "$interface" ]; then
    interface=$(awk -F: '$1 !~ /lo/ {gsub(/[[:space:]]/, "", $1); print $1; exit}' /proc/net/dev)
fi

state_file="/tmp/linux_monitor_network_${USER}_${interface:-unknown}"

read -r rx tx <<< "$(awk -F: -v iface="$interface" '
{
    name=$1
    gsub(/[[:space:]]/, "", name)
    if (name == iface) {
        n=split($2, a, /[[:space:]]+/)
        # Trim leading whitespace before splitting.
        line=$2
        sub(/^[[:space:]]+/, "", line)
        split(line, a, /[[:space:]]+/)
        print a[1], a[9]
        exit
    }
}' /proc/net/dev)"

rx=${rx:-0}; tx=${tx:-0}
now=$(date +%s)
download_speed="0.00"; upload_speed="0.00"

if [[ -f "$state_file" ]]; then
    read -r prev_rx prev_tx prev_time < "$state_file"
    elapsed=$((now-prev_time))
    if (( elapsed > 0 && rx >= prev_rx && tx >= prev_tx )); then
        download_speed=$(awk -v b="$((rx-prev_rx))" -v t="$elapsed" 'BEGIN {printf "%.2f", b/1024/t}')
        upload_speed=$(awk -v b="$((tx-prev_tx))" -v t="$elapsed" 'BEGIN {printf "%.2f", b/1024/t}')
    fi
fi

printf '%s %s %s\n' "$rx" "$tx" "$now" > "$state_file"

total_received=$((rx/1024/1024))
total_transmitted=$((tx/1024/1024))

echo "========================================"
echo "          NETWORK MONITOR"
echo "========================================"
printf "  Interface          : %s\n" "${interface:-N/A}"
printf "  Data Received      : %s MB\n" "$total_received"
printf "  Data Transmitted   : %s MB\n" "$total_transmitted"
printf "  Download Speed     : %s KB/s\n" "$download_speed"
printf "  Upload Speed       : %s KB/s\n" "$upload_speed"
echo "========================================"
