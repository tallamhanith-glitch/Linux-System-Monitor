#!/bin/bash

# Read CPU information
read -r cpu user nice system idle iowait irq softirq steal guest guest_nice < <(grep '^cpu ' /proc/stat)

# Calculate the first CPU reading
total1=$((user + nice + system + idle + iowait + irq + softirq + steal))
idle1=$((idle + iowait))

# Wait for one second
sleep 1

# Read CPU information again
read -r cpu user nice system idle iowait irq softirq steal guest guest_nice < <(grep '^cpu ' /proc/stat)

# Calculate the second CPU reading
total2=$((user + nice + system + idle + iowait + irq + softirq + steal))
idle2=$((idle + iowait))

# Calculate the difference between readings
total_difference=$((total2 - total1))
idle_difference=$((idle2 - idle1))

# Calculate CPU usage percentage
if [ "$total_difference" -gt 0 ]; then
    cpu_usage=$(( (total_difference - idle_difference) * 100 / total_difference ))
else
    cpu_usage=0
fi

# Get number of CPU cores
cpu_cores=$(grep -c '^cpu[0-9]' /proc/stat)

# Display CPU monitor
echo
echo "========================================"
echo "             CPU MONITOR"
echo "========================================"

printf "  CPU Usage          : %s%%\n" "$cpu_usage"
printf "  CPU Cores          : %s\n" "$cpu_cores"

echo "----------------------------------------"

# Check CPU usage
if [ "$cpu_usage" -ge 80 ]; then
    printf "  CPU Status         : HIGH USAGE!\n"
else
    printf "  CPU Status         : NORMAL\n"
fi

echo "========================================"
echo
