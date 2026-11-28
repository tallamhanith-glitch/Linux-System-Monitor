#!/bin/bash
# Process monitor: machine-readable rows for the graphical interface.

total_processes=$(ps -e --no-headers | wc -l)
running_processes=$(ps -eo stat --no-headers | awk '$1 ~ /^R/ {count++} END {print count+0}')

echo "========================================"
echo "          PROCESS MONITOR"
echo "========================================"
printf "  Total Processes     : %s\n" "$total_processes"
printf "  Running Processes   : %s\n" "$running_processes"
echo "----------------------------------------"
echo "  TOP 5 PROCESSES BY CPU"
echo "----------------------------------------"
printf "PID|PROCESS|CPU|MEMORY|DETAILS\n"
echo "TOTAL|$total_processes|$running_processes"
ps -eo pid,comm,%cpu,%mem --sort=-%cpu --no-headers | head -n 5 |
while read -r pid comm cpu mem; do
    printf "PROC|%s|%s|%s%%|%s%%|\n" "$pid" "$comm" "$cpu" "$mem"
done
echo "========================================"
